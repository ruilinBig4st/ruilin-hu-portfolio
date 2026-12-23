# Method description (under 300 words).
# This extends the HW3 model-based recommender with 179 features and a
# two-model XGBoost blend. All data reading, aggregation, feature construction,
# and prediction post-processing use Spark RDDs. Features summarize user and
# business rating profiles, supplied metadata, attributes, categories, cities,
# check-ins, photos, tips, and category/price preferences. Per-row rating
# aggregates remove the current training label. Tip features use supplied
# activity/text, and optional user.json supplies account/activity metadata.
# Businesses retain multiple categories. Up to 100 detailed categories with
# at least 30 training businesses define user-category histories. Sparse
# category and price preferences shrink toward the user's overall profile
# with smoothing 10. Cuisine indicators and price distributions also describe
# compatibility between the target business and the user's history.
# Two XGBoost regressors directly predict ratings, using depths 4 and 6,
# 220 trees each, learning rate 0.05, and the histogram tree method.
# A deterministic 90/10 training split selects a convex blend weight.
# Internal rating tables and category vocabulary use internal training only.
# Both models then refit on all 455854 training rows. Component predictions
# are clipped to [1,5] before blending. External labels are read only for
# evaluation after prediction; they never select weights or fit models.
# No pretrained model is loaded.
# BEGIN VALIDATION RESULTS
# Supplied platform validation, 142044 rows; Spark 3.1.2, XGBoost 0.72.
# RMSE: 0.9665315959600; MAE: 0.7518737670939.
# Absolute-error bins [0,1), [1,2), [2,3), [3,4), >=4:
# [103453, 31826, 5959, 806, 0].
# Total execution time: 582.12 seconds, including internal selection and refit.
# Observed weights: depth4=0.14445304, depth6=0.85554696.
# Internal blend RMSE: 0.9720234813.
# Hidden-grading performance has not been measured.
# END VALIDATION RESULTS

import ast
import csv
import gc
import json
import math
import os
import re
import sys
import tempfile
import time
import zlib

SHRINKAGE = 10.0
NUM_TREES = 220
MODEL_DEPTHS = (4, 6)
MODEL_THREADS = 2
DATA_PARTITIONS = 8
INTERNAL_VALIDATION_FRACTION = 0.10
SPLIT_SEED = 553
FINE_CATEGORY_LIMIT = 100
FINE_CATEGORY_MIN_BUSINESSES = 30
PREFERENCE_SHRINKAGE = 10.0


FEATURE_NAMES = (
    "user_mean", "user_log_count", "user_variance",
    "user_low_fraction", "user_high_fraction", "user_smoothed_mean",
    "business_mean", "business_log_count", "business_variance",
    "business_low_fraction", "business_high_fraction", "business_smoothed_mean",
    "metadata_business_stars", "metadata_business_log_review_count",
    "latitude", "longitude", "is_open", "price_range",
    "takeout", "delivery", "reservations", "outdoor_seating",
    "credit_cards", "good_for_kids", "category_count", "open_days",
    "mean_of_user_and_business", "user_plus_metadata_mean",
    "business_mean_minus_metadata_mean",
    "user_residual_mean", "user_smoothed_residual", "user_residual_variance",
    "business_stars_plus_user_bias"
)

def parse_training_row(line):
    row = next(csv.reader([line]))
    return row[0], row[1], float(row[2])

def parse_test_row(line):
    row = next(csv.reader([line]))
    # The optional third column is never used to build features or fit the model.
    return row[0], row[1]

def rating_statistics(rating):
    return 1, rating, rating * rating, int(rating <= 2), int(rating >= 4)

def add_statistics(left, right):
    return tuple(a + b for a, b in zip(left, right))

def profile_features(statistics, excluded_rating, global_average):
    count, total, squared_total, low_count, high_count = statistics

    # For a training row, remove its own label from its aggregate features.
    if excluded_rating is not None:
        count -= 1
        total -= excluded_rating
        squared_total -= excluded_rating * excluded_rating
        low_count -= int(excluded_rating <= 2)
        high_count -= int(excluded_rating >= 4)

    if count == 0:
        return [global_average, 0.0, 0.0, 0.0, 0.0, global_average]

    average = total / count
    variance = max(0.0, squared_total / count - average * average)
    smoothed_average = (total + SHRINKAGE * global_average) / (count + SHRINKAGE)
    return [
        average, math.log1p(count), variance,
        low_count / count, high_count / count, smoothed_average
    ]

def numeric_value(value):
    try:
        result = float(value)
        return result if math.isfinite(result) else float("nan")
    except (TypeError, ValueError):
        return float("nan")

def boolean_value(value):
    text = str(value).strip().strip("'\"").lower()
    if text in ("true", "1", "yes"):
        return 1.0
    if text in ("false", "0", "no"):
        return 0.0
    return float("nan")

def business_features(record):
    attributes = record.get("attributes") or {}
    categories = record.get("categories")
    hours = record.get("hours")
    review_count = numeric_value(record.get("review_count"))
    log_review_count = (
        math.log1p(review_count)
        if math.isfinite(review_count) and review_count >= 0
        else float("nan")
    )
    return [
        numeric_value(record.get("stars")),
        log_review_count,
        numeric_value(record.get("latitude")),
        numeric_value(record.get("longitude")),
        numeric_value(record.get("is_open")),
        numeric_value(attributes.get("RestaurantsPriceRange2")),
        boolean_value(attributes.get("RestaurantsTakeOut")),
        boolean_value(attributes.get("RestaurantsDelivery")),
        boolean_value(attributes.get("RestaurantsReservations")),
        boolean_value(attributes.get("OutdoorSeating")),
        boolean_value(attributes.get("BusinessAcceptsCreditCards")),
        boolean_value(attributes.get("GoodForKids")),
        float(len(categories.split(","))) if categories else float("nan"),
        float(len(hours)) if isinstance(hours, dict) else float("nan")
    ]

def user_residual_statistics(row, metadata, global_average):
    user_id, business_id, rating = row
    extra = metadata.get(business_id)
    business_average = extra[0] if extra else global_average
    if not math.isfinite(business_average):
        business_average = global_average
    residual = rating - business_average
    return user_id, (1, residual, residual * residual)

def bias_features(statistics, excluded_residual=None):
    count, total, squared_total = statistics
    if excluded_residual is not None:
        count -= 1
        total -= excluded_residual
        squared_total -= excluded_residual * excluded_residual
    if count == 0:
        return [0.0, 0.0, 0.0]
    average = total / count
    return [
        average,
        total / (count + SHRINKAGE),
        max(0.0, squared_total / count - average * average)
    ]

def original_features(row, tables, training=False):
    user_id, business_id = row[:2]
    user_statistics, business_statistics, metadata, global_average, user_bias_statistics = tables
    empty_statistics = (0, 0.0, 0.0, 0, 0)
    excluded_rating = row[2] if training else None

    user = profile_features(
        user_statistics.get(user_id, empty_statistics),
        excluded_rating, global_average
    )
    business = profile_features(
        business_statistics.get(business_id, empty_statistics),
        excluded_rating, global_average
    )
    extra = list(metadata.get(business_id, [float("nan")] * 14))
    if not math.isfinite(extra[0]):
        extra[0] = global_average

    # A user's rating tendency after accounting for the businesses they visit.
    # For training, remove this row's own residual as well as its raw rating.
    excluded_residual = row[2] - extra[0] if training else None
    bias = bias_features(
        user_bias_statistics.get(user_id, (0, 0.0, 0.0)), excluded_residual
    )
    return user + business + extra + [
        (user[0] + business[0]) / 2.0,
        user[5] + extra[0] - global_average,
        business[0] - extra[0]
    ] + bias + [extra[0] + bias[1]]

def libsvm_line(label, features):
    # XGBoost 0.72 reads this native format, so no NumPy/Pandas import is needed.
    # Missing metadata is omitted; observed zeros remain explicit values.
    if len(features) != len(FEATURE_NAMES):
        raise ValueError("Unexpected feature count")
    fields = [str(label)]
    for index, value in enumerate(features):
        if math.isfinite(value):
            fields.append("{}:{:.9g}".format(index, value))
    return " ".join(fields) + "\n"


HW3_FEATURE_NAMES = FEATURE_NAMES
CATEGORY_NAMES = (
    'Restaurants', 'Food', 'Nightlife', 'Bars', 'Shopping',
    'Beauty & Spas', 'Health & Medical', 'Home Services', 'Automotive',
    'Active Life', 'Event Planning & Services', 'Arts & Entertainment',
    'Hotels & Travel', 'Local Services', 'Professional Services'
)
EXTRA_BUSINESS_NAMES = (
    'bike_parking', 'has_tv', 'good_for_groups', 'appointment_only',
    'wheelchair', 'dogs_allowed', 'caters', 'wifi', 'noise', 'alcohol',
    'parking_lot', 'parking_street', 'parking_garage', 'parking_valet',
    'category_restaurants', 'category_food', 'category_nightlife', 'category_bars',
    'category_shopping', 'category_beauty', 'category_health', 'category_home',
    'category_automotive', 'category_active', 'category_events', 'category_arts',
    'category_hotels', 'category_local', 'category_professional',
    'checkin_log_total', 'checkin_log_slots', 'checkin_weekend_fraction',
    'checkin_night_fraction', 'photo_log_total', 'photo_food_fraction',
    'photo_inside_fraction', 'photo_outside_fraction', 'photo_drink_fraction',
    'photo_menu_fraction'
)
HISTORY_NAMES = (
    'history_business_stars_mean', 'history_business_stars_std',
    'history_price_mean', 'target_minus_history_stars',
    'target_minus_history_price', 'latitude_distance', 'longitude_distance',
    'history_log_popularity_mean', 'target_minus_history_popularity',
    'category_log_count', 'category_residual_mean', 'category_residual_shrunk',
    'city_log_count', 'city_residual_mean', 'city_residual_shrunk',
    'business_training_fraction'
)
USER_FIELDS = (
    'review_count', 'fans', 'useful', 'funny', 'cool',
    'compliment_hot', 'compliment_more', 'compliment_profile',
    'compliment_cute', 'compliment_list', 'compliment_note',
    'compliment_plain', 'compliment_cool', 'compliment_funny',
    'compliment_writer', 'compliment_photos'
)
USER_NAMES = (
    'metadata_user_stars', 'metadata_user_log_reviews', 'metadata_user_log_fans',
    'metadata_user_log_useful', 'metadata_user_log_funny', 'metadata_user_log_cool',
    'metadata_user_log_compliment_hot', 'metadata_user_log_compliment_more',
    'metadata_user_log_compliment_profile', 'metadata_user_log_compliment_cute',
    'metadata_user_log_compliment_list', 'metadata_user_log_compliment_note',
    'metadata_user_log_compliment_plain', 'metadata_user_log_compliment_cool',
    'metadata_user_log_compliment_funny', 'metadata_user_log_compliment_writer',
    'metadata_user_log_compliment_photos', 'metadata_user_account_start',
    'metadata_user_log_friends', 'metadata_user_elite_years',
    'metadata_user_missing', 'metadata_user_plus_business_bias'
)
TIP_NAMES = tuple(
    group + '_' + name
    for group in ('user_tip', 'business_tip', 'pair_tip')
    for name in ('log_count', 'log_mean_likes', 'log_mean_chars',
                 'positive_fraction', 'negative_fraction', 'log_mean_words')
) + ('pair_tip_sentiment', 'business_minus_user_tip_sentiment')
CUISINE_NAMES = (
    'Chinese', 'Japanese', 'Italian', 'Mexican', 'American (Traditional)',
    'American (New)', 'Breakfast & Brunch', 'Sandwiches', 'Coffee & Tea',
    'Pizza', 'Burgers', 'Seafood', 'Desserts', 'Fast Food', 'Sushi Bars',
    'Cafes', 'Asian Fusion', 'Thai', 'Indian', 'Vietnamese', 'Korean',
    'Mediterranean', 'Steakhouses', 'Vegetarian'
)
FINE_PREFERENCE_NAMES = (
    'fine_category_log_count', 'fine_category_observed_fraction',
    'fine_history_log_count_mean', 'fine_history_log_count_max',
    'fine_history_share_mean', 'fine_history_share_max',
    'fine_rating_smoothed_mean', 'fine_residual_smoothed_mean',
    'fine_residual_smoothed_min', 'fine_residual_smoothed_max',
    'fine_residual_lift', 'fine_rating_lift', 'fine_expected_rating',
    'fine_history_price_mean', 'fine_target_price_difference',
    'fine_target_price_absolute_difference', 'fine_price_observed_fraction',
    'history_price_std', 'target_price_standardized_difference',
    'history_target_price_fraction', 'history_target_price_distance',
    'history_target_price_surprisal', 'target_minus_history_price_mode',
    'price_residual_smoothed', 'price_expected_rating'
) + tuple('cuisine_' + str(i) for i in range(len(CUISINE_NAMES)))
FEATURE_NAMES = (HW3_FEATURE_NAMES + EXTRA_BUSINESS_NAMES + HISTORY_NAMES +
                 TIP_NAMES + USER_NAMES + FINE_PREFERENCE_NAMES)
POSITIVE = frozenset(('good great best love loved excellent amazing awesome '
    'delicious perfect favorite wonderful friendly recommend fantastic tasty '
    'fresh nice outstanding superb yummy phenomenal incredible delightful '
    'helpful attentive').split())
NEGATIVE = frozenset(('bad worst terrible horrible awful rude slow disappointed '
    'disappointing poor overpriced bland dirty cold avoid sucks mediocre '
    'disgusting terrible tasteless burnt stale unhappy unfriendly expensive').split())


def log_value(value):
    value = numeric_value(value)
    return math.log1p(max(0.0, value)) if math.isfinite(value) else float('nan')


def dictionary_value(value):
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            parsed = ast.literal_eval(value)
            return parsed if isinstance(parsed, dict) else {}
        except (ValueError, SyntaxError):
            pass
    return {}


def text_value(value):
    return str(value).strip().strip("u'\"").lower()


def extended_business(record):
    a = record.get('attributes') or {}
    categories = set(x.strip() for x in (record.get('categories') or '').split(','))
    parking = dictionary_value(a.get('BusinessParking'))
    wifi = {'no': 0.0, 'paid': 1.0, 'free': 2.0}.get(text_value(a.get('WiFi')), float('nan'))
    noise = {'quiet': 0.0, 'average': 1.0, 'loud': 2.0, 'very_loud': 3.0}.get(text_value(a.get('NoiseLevel')), float('nan'))
    alcohol = {'none': 0.0, 'beer_and_wine': 1.0, 'full_bar': 2.0}.get(text_value(a.get('Alcohol')), float('nan'))
    extra = [boolean_value(a.get(k)) for k in (
        'BikeParking', 'HasTV', 'RestaurantsGoodForGroups', 'ByAppointmentOnly',
        'WheelchairAccessible', 'DogsAllowed', 'Caters'
    )] + [wifi, noise, alcohol]
    extra += [boolean_value(parking.get(k)) for k in ('lot', 'street', 'garage', 'valet')]
    extra += [float(c in categories) for c in CATEGORY_NAMES]
    group = next((i for i, name in enumerate(CATEGORY_NAMES) if name in categories), len(CATEGORY_NAMES))
    # Keep location text only as a key; do not assign unstable numeric IDs.
    city = (record.get('state') or '', record.get('city') or '')
    return extra, group, city, tuple(sorted(categories))


def detailed_categories(record):
    return tuple(sorted(set(c.strip() for c in
                            (record.get('categories') or '').split(',')
                            if c.strip() and c.strip() not in CATEGORY_NAMES)))


def fine_category_statistics(row, metadata, business_info, vocabulary, global_average):
    user_id, business_id, rating = row
    info = business_info.get(business_id)
    if info is None:
        return []
    b = metadata.get(business_id, [float('nan')] * 14)
    base = b[0] if math.isfinite(b[0]) else global_average
    price = b[5]
    price_count = int(math.isfinite(price))
    statistics = (1, rating, rating - base, price_count,
                  price if price_count else 0.0)
    return [((user_id, category), statistics) for category in info[3]
            if category in vocabulary]


def price_bucket(value):
    if math.isfinite(value) and value in (1.0, 2.0, 3.0, 4.0):
        return int(value) - 1
    return None


def price_statistics(row, metadata, global_average):
    b = metadata.get(row[1], [float('nan')] * 14)
    base = b[0] if math.isfinite(b[0]) else global_average
    bucket = price_bucket(b[5])
    values = [0.0] * 8
    if bucket is not None:
        values[2 * bucket] = 1.0
        values[2 * bucket + 1] = row[2] - base
    return row[0], tuple(values)


def fine_preference_features(row, business_info, history, fine_tables,
                             basic, training):
    vocabulary, category_profiles, price_profiles = fine_tables
    user_id, business_id = row[:2]
    info = business_info.get(business_id, (None, None, None, ()))
    categories = info[3]
    target_categories = [c for c in categories if c in vocabulary]
    profile = category_profiles.get(user_id, {})
    user_count = math.expm1(basic[1])
    user_mean = basic[5]
    base = basic[12]
    user_bias = basic[-1] - base
    price = basic[17]
    history_price = history[2]
    residual = row[2] - base if training else None
    counts, ratings, biases, prices, price_seen = [], [], [], [], []
    for category in target_categories:
        count, rating_sum, residual_sum, price_count, price_sum = profile.get(
            category, (0, 0.0, 0.0, 0, 0.0))
        # The target row contributes to every one of its categories. Remove it
        # from all of them, including the non-label history/price features.
        if training:
            count -= 1
            rating_sum -= row[2]
            residual_sum -= residual
            if math.isfinite(price):
                price_count -= 1
                price_sum -= price
        if count < 0 or price_count < 0:
            raise ValueError('Invalid leave-one-out preference statistics')
        counts.append(count)
        ratings.append((rating_sum + PREFERENCE_SHRINKAGE * user_mean) /
                       (count + PREFERENCE_SHRINKAGE))
        biases.append((residual_sum + PREFERENCE_SHRINKAGE * user_bias) /
                      (count + PREFERENCE_SHRINKAGE))
        price_seen.append(float(price_count > 0))
        if math.isfinite(history_price):
            prices.append((price_sum + PREFERENCE_SHRINKAGE * history_price) /
                          (price_count + PREFERENCE_SHRINKAGE))
        else:
            prices.append(price_sum / price_count if price_count else float('nan'))

    def mean(values, default):
        return sum(values) / len(values) if values else default

    valid_prices = [x for x in prices if math.isfinite(x)]
    category_price = mean(valid_prices, history_price)
    category_bias = mean(biases, user_bias)
    category_rating = mean(ratings, user_mean)
    features = [
        math.log1p(len(target_categories)),
        mean([float(c > 0) for c in counts], 0.0),
        math.log1p(mean(counts, 0.0)), math.log1p(max(counts) if counts else 0),
        mean(counts, 0.0) / max(1.0, user_count),
        (max(counts) if counts else 0) / max(1.0, user_count),
        category_rating, category_bias,
        min(biases) if biases else user_bias,
        max(biases) if biases else user_bias,
        category_bias - user_bias, category_rating - user_mean,
        base + category_bias, category_price, price - category_price,
        mean([abs(price - p) for p in valid_prices], abs(price - history_price)),
        mean(price_seen, 0.0)
    ]
    price_summary = list(price_profiles.get(user_id, (0.0,) * 8))
    bucket = price_bucket(price)
    if training and bucket is not None:
        price_summary[2 * bucket] -= 1.0
        price_summary[2 * bucket + 1] -= residual
    price_counts = price_summary[::2]
    total = sum(price_counts)
    if total > 0:
        price_mean = sum((i + 1) * n for i, n in enumerate(price_counts)) / total
        variance = sum(n * (i + 1 - price_mean) ** 2
                       for i, n in enumerate(price_counts)) / total
        price_std = math.sqrt(max(0.0, variance))
        mode = max(range(4), key=lambda i: price_counts[i]) + 1
        distance = sum(n * abs(price - i - 1)
                       for i, n in enumerate(price_counts)) / total
    else:
        price_mean, price_std, mode, distance = history_price, 0.0, float('nan'), float('nan')
    count = price_counts[bucket] if bucket is not None else 0.0
    price_bias = ((price_summary[2 * bucket + 1] + PREFERENCE_SHRINKAGE * user_bias) /
                  (count + PREFERENCE_SHRINKAGE)) if bucket is not None else user_bias
    features += [
        price_std, (price - price_mean) / (price_std + 0.5),
        count / total if total > 0 and bucket is not None else float('nan'),
        distance, -math.log((count + 1.0) / (total + 4.0)) if bucket is not None else float('nan'),
        price - mode, price_bias, base + price_bias
    ]
    features += [float(category in categories) for category in CUISINE_NAMES]
    return features


def checkin_features(record):
    slots = record.get('time') or {}
    total = float(sum(slots.values()))
    weekend = sum(v for k, v in slots.items() if k.split('-')[0] in ('Sat', 'Sun'))
    night = sum(v for k, v in slots.items() if int(k.rsplit('-', 1)[1]) >= 18 or int(k.rsplit('-', 1)[1]) < 6)
    return [math.log1p(total), math.log1p(len(slots)), weekend / max(total, 1.0), night / max(total, 1.0)]


def photo_statistics(record):
    label = record.get('label')
    return (1,) + tuple(int(label == name) for name in ('food', 'inside', 'outside', 'drink', 'menu'))


def finish_photos(stats):
    return [math.log1p(stats[0])] + [value / stats[0] for value in stats[1:]]


def metadata_user_features(record):
    date = str(record.get('yelping_since') or '')[:10].split('-')
    try:
        start = float(int(date[0]) * 12 + int(date[1]))
    except (ValueError, IndexError):
        start = float('nan')
    friends = record.get('friends')
    elite = record.get('elite')
    if 'friend_count' in record:
        friend_count = numeric_value(record['friend_count'])
    elif isinstance(friends, list):
        friend_count = len(friends)
    else:
        friend_count = len([x for x in str(friends or '').split(',') if x.strip() and x.strip() != 'None'])
    if 'elite_count' in record:
        elite_count = numeric_value(record['elite_count'])
    elif isinstance(elite, list):
        elite_count = len(elite)
    else:
        elite_count = len([x for x in str(elite or '').split(',') if x.strip() and x.strip() != 'None'])
    return [numeric_value(record.get('average_stars'))] + [log_value(record.get(k)) for k in USER_FIELDS] + [start, log_value(friend_count), float(elite_count), 0.0]


def business_history_values(business_id, metadata):
    row = metadata.get(business_id, [float('nan')] * 14)
    # Count/sum/squared-sum triples support removing the current business.
    values = [row[i] for i in (0, 5, 2, 3, 1)]
    result = []
    for value in values:
        result.extend((1, value, value * value) if math.isfinite(value) else (0, 0.0, 0.0))
    return tuple(result)


def history_features(user_id, business_id, rating, tables, training):
    metadata, history, category_stats, city_stats, business_info, global_average, business_stats = tables
    own = business_history_values(business_id, metadata)
    summary = list(history.get(user_id, (0.0,) * 15))
    if training:
        summary = [a - b for a, b in zip(summary, own)]
    averages = []
    defaults = (global_average,) + (float('nan'),) * 4
    for i, default in zip(range(0, 15, 3), defaults):
        averages.append(summary[i + 1] / summary[i] if summary[i] > 0 else default)
    variance = max(0.0, summary[2] / summary[0] - averages[0] ** 2) if summary[0] > 0 else 0.0
    b = metadata.get(business_id, [float('nan')] * 14)
    info = business_info.get(business_id, ([], len(CATEGORY_NAMES), ('', '')))
    base = b[0] if math.isfinite(b[0]) else global_average
    residual = rating - base if training else None
    group_values = []
    for table, key in ((category_stats, (user_id, info[1])), (city_stats, (user_id, info[2]))):
        count, total, squared = table.get(key, (0, 0.0, 0.0))
        if training:
            count -= 1
            total -= residual
        group_values += [math.log1p(max(0, count)), total / count if count > 0 else 0.0, total / (max(0, count) + 10.0)]
    count = business_stats.get(business_id, (0,))[0] - int(training)
    all_count = math.expm1(b[1]) if math.isfinite(b[1]) else float('nan')
    return [
        averages[0], math.sqrt(variance), averages[1],
        base - averages[0], b[5] - averages[1],
        abs(b[2] - averages[2]), abs(b[3] - averages[3]),
        averages[4], b[1] - averages[4]
    ] + group_values + [max(0, count) / max(1.0, all_count)]


def make_features(row, tables, training=False):
    old_tables, business_info, checkins, photos, history_tables, users, tips, fine_tables = tables
    user_id, business_id = row[:2]
    basic = original_features(row, old_tables, training)
    more = list(business_info.get(business_id, ([float('nan')] * 29, None, None))[0])
    more += checkins.get(business_id, [0.0] * 4)
    more += photos.get(business_id, [0.0] * 6)
    history = history_features(user_id, business_id, row[2] if training else None, history_tables, training)
    user = list(users.get(user_id, [float('nan')] * 20 + [1.0]))
    user_mean = user[0]
    global_average = old_tables[3]
    user += [basic[12] + user_mean - global_average if math.isfinite(user_mean) else basic[-1]]
    fine = fine_preference_features(row, business_info, history,
                                   fine_tables, basic, training)
    return basic + more + history + tip_features((user_id, business_id), tips) + user + fine


def tip_statistics(record):
    words = re.findall(r"[a-z]+", str(record.get('text') or '').lower())
    positive = negative = 0
    for i, word in enumerate(words):
        negated = i > 0 and words[i - 1] in ('not', 'no', 'never')
        if word in POSITIVE:
            negative += int(negated)
            positive += int(not negated)
        elif word in NEGATIVE:
            positive += int(negated)
            negative += int(not negated)
    return (1, float(record.get('likes') or 0),
            len(str(record.get('text') or '')), positive, negative, len(words))


def tip_profile(stats):
    count, likes, chars, positive, negative, words = stats
    if count == 0:
        return [0.0] * 6
    return [math.log1p(count), math.log1p(max(0, likes) / count),
            math.log1p(chars / count), positive / max(1, words),
            negative / max(1, words), math.log1p(words / count)]


def tip_features(pair, tables):
    user_id, business_id = pair
    users, businesses, pairs = tables
    user = users.get(user_id, [0.0] * 6)
    business = businesses.get(business_id, [0.0] * 6)
    target = pairs.get(pair, [0.0] * 6)
    return user + business + target + [
        target[3] - target[4], business[3] - business[4] - user[3] + user[4]
    ]


def residual_group(row, metadata, business_info, global_average, by_city=False):
    user_id, business_id, rating = row
    b = metadata.get(business_id, [global_average])
    average = b[0] if math.isfinite(b[0]) else global_average
    info = business_info.get(business_id, ([], len(CATEGORY_NAMES), ('', '')))
    key = (user_id, info[2] if by_city else info[1])
    residual = rating - average
    return key, (1, residual, residual * residual)


def get_json_rdd(sc, path):
    return sc.textFile(path, minPartitions=DATA_PARTITIONS).filter(lambda line: bool(line.strip())).map(json.loads)


def read_pairs(sc, path, training=False):
    parser = parse_training_row if training else parse_test_row
    return (sc.textFile(path, minPartitions=DATA_PARTITIONS)
            .filter(lambda line: bool(line.strip()) and not line.lstrip('\ufeff').startswith('user_id,'))
            .map(parser))


def has_rating_column(header):
    columns = next(csv.reader([header.lstrip('\ufeff')]))
    return len(columns) >= 3 and columns[2].strip().lower() == 'stars'


def error_statistics(pair):
    prediction, actual = pair
    if not math.isfinite(actual):
        raise ValueError('Evaluation encountered a non-finite rating')
    error = abs(prediction - actual)
    bucket = min(4, int(error))
    return (1, error, error * error) + tuple(int(i == bucket) for i in range(5))


def evaluate_predictions(sc, test_path, prediction_rdd, expected_count):
    # This function is called only after fitting and writing all predictions.
    # Labels are never passed to feature construction, fitting, or tuning.
    header = sc.textFile(test_path, minPartitions=DATA_PARTITIONS).first()
    if not has_rating_column(header) or expected_count == 0:
        print('Evaluation: no labeled rows; predictions were written.', flush=True)
        return
    actual = (read_pairs(sc, test_path, training=True).zipWithIndex()
              .map(lambda item: (item[1], item[0][2])))
    predicted = prediction_rdd.map(lambda row: (row[0], row[3]))
    # Index keys preserve duplicate requests and use the same input ordering.
    statistics = (predicted.join(actual, numPartitions=DATA_PARTITIONS)
                  .values().map(error_statistics)
                  .fold((0, 0.0, 0.0, 0, 0, 0, 0, 0), add_statistics))
    if statistics[0] != expected_count:
        raise ValueError('Evaluation rows do not match prediction rows')
    print('Evaluation rows:', statistics[0], flush=True)
    print('RMSE:', math.sqrt(statistics[2] / statistics[0]), flush=True)
    print('MAE:', statistics[1] / statistics[0], flush=True)
    print('Error distribution [0,1), [1,2), [2,3), [3,4), >=4:',
          list(statistics[3:]), flush=True)


def prediction_result(row):
    index, user_id, business_id, prediction = row
    if not math.isfinite(prediction):
        raise ValueError('The model returned a non-finite prediction')
    return index, user_id, business_id, max(1.0, min(5.0, prediction))


def build_tables(sc, training_rdd, test_pairs_rdd, folder_path):
    from pyspark import StorageLevel

    user_statistics = training_rdd.map(lambda row: (row[0], rating_statistics(row[2]))).reduceByKey(add_statistics).collectAsMap()
    business_statistics = training_rdd.map(lambda row: (row[1], rating_statistics(row[2]))).reduceByKey(add_statistics).collectAsMap()
    total = training_rdd.map(lambda row: rating_statistics(row[2])).reduce(add_statistics)
    global_average = total[1] / total[0]
    needed_businesses = sc.broadcast(set(training_rdd.map(lambda row: row[1]).union(test_pairs_rdd.map(lambda row: row[1])).distinct().collect()))
    needed_users = sc.broadcast(set(training_rdd.map(lambda row: row[0]).union(test_pairs_rdd.map(lambda row: row[0])).distinct().collect()))
    businesses = (get_json_rdd(sc, os.path.join(folder_path, 'business.json'))
                  .filter(lambda row: row['business_id'] in needed_businesses.value)
                  .persist(StorageLevel.MEMORY_AND_DISK))
    metadata = businesses.map(lambda row: (row['business_id'], business_features(row))).collectAsMap()
    business_info = businesses.map(lambda row: (row['business_id'], extended_business(row))).collectAsMap()
    training_businesses = sc.broadcast(set(business_statistics))
    # Select frequent detailed labels from training businesses only. All raw
    # labels remain in business_info; broad categories retain their old features.
    vocabulary = (businesses.filter(lambda row: row['business_id'] in training_businesses.value)
                  .flatMap(lambda row: [(category, 1) for category in detailed_categories(row)])
                  .reduceByKey(lambda a, b: a + b)
                  .filter(lambda item: item[1] >= FINE_CATEGORY_MIN_BUSINESSES)
                  .takeOrdered(FINE_CATEGORY_LIMIT, key=lambda item: (-item[1], item[0])))
    fine_vocabulary = dict(vocabulary)
    training_businesses.destroy(blocking=True)
    businesses.unpersist(blocking=True)
    checkins = {}
    path = os.path.join(folder_path, 'checkin.json')
    if os.path.isfile(path):
        checkins = (get_json_rdd(sc, path).filter(lambda row: row['business_id'] in needed_businesses.value)
                    .map(lambda row: (row['business_id'], checkin_features(row))).collectAsMap())
    photos = {}
    path = os.path.join(folder_path, 'photo.json')
    if os.path.isfile(path):
        photos = (get_json_rdd(sc, path).filter(lambda row: row['business_id'] in needed_businesses.value)
                  .map(lambda row: (row['business_id'], photo_statistics(row)))
                  .reduceByKey(add_statistics).mapValues(finish_photos).collectAsMap())
    metadata_bc = sc.broadcast(metadata)
    business_info_bc = sc.broadcast(business_info)
    bias = training_rdd.map(lambda row: user_residual_statistics(row, metadata_bc.value, global_average)).reduceByKey(add_statistics).collectAsMap()
    history = training_rdd.map(lambda row: (row[0], business_history_values(row[1], metadata_bc.value))).reduceByKey(add_statistics).collectAsMap()
    categories = training_rdd.map(lambda row: residual_group(row, metadata_bc.value, business_info_bc.value, global_average)).reduceByKey(add_statistics).collectAsMap()
    cities = training_rdd.map(lambda row: residual_group(row, metadata_bc.value, business_info_bc.value, global_average, True)).reduceByKey(add_statistics).collectAsMap()
    fine_vocabulary_bc = sc.broadcast(fine_vocabulary)
    fine_profiles = (training_rdd.flatMap(lambda row: fine_category_statistics(
                        row, metadata_bc.value, business_info_bc.value,
                        fine_vocabulary_bc.value, global_average))
                     .reduceByKey(add_statistics)
                     .map(lambda item: (item[0][0], (item[0][1], item[1])))
                     .groupByKey(numPartitions=DATA_PARTITIONS)
                     .mapValues(dict).collectAsMap())
    price_profiles = (training_rdd.map(lambda row: price_statistics(row, metadata_bc.value, global_average))
                      .reduceByKey(add_statistics).collectAsMap())
    fine_vocabulary_bc.destroy(blocking=True)
    print('Detailed category vocabulary:', sorted(fine_vocabulary), flush=True)
    print('User-category profiles:', sum(len(p) for p in fine_profiles.values()), flush=True)
    users = {}
    path = os.path.join(folder_path, 'user.json')
    if os.path.isfile(path):
        users = (get_json_rdd(sc, path).filter(lambda row: row['user_id'] in needed_users.value)
                 .map(lambda row: (row['user_id'], metadata_user_features(row))).collectAsMap())
    tips = ({}, {}, {})
    path = os.path.join(folder_path, 'tip.json')
    if os.path.isfile(path):
        tip_rows = (get_json_rdd(sc, path)
                    .filter(lambda row: row['user_id'] in needed_users.value or row['business_id'] in needed_businesses.value)
                    .map(lambda row: (row['user_id'], row['business_id'], tip_statistics(row)))
                    .persist(StorageLevel.MEMORY_AND_DISK))
        user_tips = (tip_rows.filter(lambda row: row[0] in needed_users.value)
                     .map(lambda row: (row[0], row[2])).reduceByKey(add_statistics)
                     .mapValues(tip_profile).collectAsMap())
        business_tips = (tip_rows.filter(lambda row: row[1] in needed_businesses.value)
                         .map(lambda row: (row[1], row[2])).reduceByKey(add_statistics)
                         .mapValues(tip_profile).collectAsMap())
        pair_tips = (tip_rows.filter(lambda row: row[0] in needed_users.value and row[1] in needed_businesses.value)
                     .map(lambda row: ((row[0], row[1]), row[2])).reduceByKey(add_statistics)
                     .mapValues(tip_profile).collectAsMap())
        tips = (user_tips, business_tips, pair_tips)
        tip_rows.unpersist(blocking=True)
    # All table-building actions are complete; these temporary broadcasts
    # must not overlap with the combined feature-table broadcast below.
    for variable in (needed_businesses, needed_users, metadata_bc, business_info_bc):
        variable.destroy(blocking=True)
    print('User metadata records:', len(users), flush=True)
    old = (user_statistics, business_statistics, metadata, global_average, bias)
    history_tables = (metadata, history, categories, cities, business_info, global_average, business_statistics)
    fine_tables = (fine_vocabulary, fine_profiles, price_profiles)
    return old, business_info, checkins, photos, history_tables, users, tips, fine_tables


def is_internal_validation(row):
    # Stable across Python processes/partitions; duplicate pairs stay together.
    key = '{}\x1f{}\x1f{}'.format(SPLIT_SEED, row[0], row[1])
    value = zlib.crc32(key.encode('utf-8')) & 0xffffffff
    return value < int(INTERNAL_VALIDATION_FRACTION * 4294967296)


def elapsed(timings, name, start):
    timings[name] = time.perf_counter() - start
    print('{}: {:.2f} seconds'.format(name, timings[name]), flush=True)


def write_feature_bundle(sc, training_rdd, indexed_requests, folder, directory,
                         phase, timings):
    # Internal requests may carry labels for scoring, but make_features sees
    # only their first two fields. All rating histories use training_rdd only.
    start = time.perf_counter()
    tables = build_tables(sc, training_rdd,
                          indexed_requests.map(lambda item: item[1][:2]), folder)
    global_average = tables[0][3]
    tables_bc = sc.broadcast(tables)
    train_path = os.path.join(directory, phase + '_train.libsvm')
    request_path = os.path.join(directory, phase + '_requests.libsvm')
    labels, actual, indexed_pairs = [], [], []
    try:
        training_features = training_rdd.map(lambda row: (
            row[2], libsvm_line(row[2], make_features(row, tables_bc.value, True))))
        request_features = indexed_requests.map(lambda item: (
            item[0], item[1][:2], item[1][2] if len(item[1]) > 2 else None,
            libsvm_line(0.0, make_features(item[1][:2], tables_bc.value, False))))
        print('{}: writing training features...'.format(phase), flush=True)
        with open(train_path, 'w') as f:
            for label, line in training_features.toLocalIterator(prefetchPartitions=False):
                f.write(line)
                labels.append(label)
        print('{}: writing prediction features...'.format(phase), flush=True)
        with open(request_path, 'w') as f:
            for index, pair, label, line in request_features.toLocalIterator(prefetchPartitions=False):
                f.write(line)
                indexed_pairs.append((index, pair))
                actual.append(label)
    finally:
        tables_bc.destroy(blocking=True)
    del tables, training_features, request_features
    gc.collect()
    elapsed(timings, phase + '_features_seconds', start)
    print('{} rows: train={}, predict={}'.format(
        phase, len(labels), len(indexed_pairs)), flush=True)
    return {'train_path': train_path, 'request_path': request_path,
            'labels': labels, 'actual': actual, 'indexed_pairs': indexed_pairs,
            'global_average': global_average}


def fit_depth_models(bundle, phase, timings):
    from xgboost import XGBRegressor

    predictions = {}
    for depth in MODEL_DEPTHS:
        print('{}: fitting depth {}...'.format(phase, depth), flush=True)
        start = time.perf_counter()
        model = XGBRegressor(
            objective='reg:linear', n_estimators=NUM_TREES,
            learning_rate=0.05, max_depth=depth,
            min_child_weight=10, subsample=0.9, colsample_bytree=0.9,
            reg_lambda=5.0, tree_method='hist', n_jobs=MODEL_THREADS,
            random_state=553, base_score=bundle['global_average'], silent=True
        )
        model.fit(bundle['train_path'], bundle['labels'])
        elapsed(timings, '{}_depth{}_fit_seconds'.format(phase, depth), start)
        start = time.perf_counter()
        prediction = (model.predict(bundle['request_path'])
                      if bundle['indexed_pairs'] else [])
        if len(prediction) != len(bundle['indexed_pairs']):
            raise ValueError('Prediction count does not match input')
        predictions[depth] = prediction
        elapsed(timings, '{}_depth{}_predict_seconds'.format(phase, depth), start)
        del model
        gc.collect()
    return predictions


def bounded_prediction(value):
    if not math.isfinite(value):
        raise ValueError('The model returned a non-finite prediction')
    return max(1.0, min(5.0, value))


def blend_error_statistics(row):
    actual, prediction4, prediction6 = row
    if not math.isfinite(actual):
        raise ValueError('Internal validation encountered a non-finite rating')
    error4 = bounded_prediction(prediction4) - actual
    error6 = bounded_prediction(prediction6) - actual
    return (1, error4, error6, error4 * error4, error6 * error6,
            error4 * error6, int(abs(error4) < abs(error6)),
            int(abs(error6) < abs(error4)), int(error4 * error6 < 0))


def blend_summary(statistics):
    count, sum4, sum6, square4, square6, cross, wins4, wins6, opposite = statistics
    if count == 0:
        raise ValueError('Internal validation has no rows')
    # Exact least-squares solution for w*p4 + (1-w)*p6 on this holdout.
    # Including endpoints means blending cannot worsen the internal MSE.
    denominator = max(0.0, square4 + square6 - 2.0 * cross)
    weight4 = (max(0.0, min(1.0, (square6 - cross) / denominator))
               if denominator > 1e-12 * max(1.0, square4 + square6) else 0.5)
    weight6 = 1.0 - weight4
    blend_mse = max(0.0, (weight4 * weight4 * square4 +
                         weight6 * weight6 * square6 +
                         2.0 * weight4 * weight6 * cross) / count)
    variance4 = max(0.0, square4 - sum4 * sum4 / count)
    variance6 = max(0.0, square6 - sum6 * sum6 / count)
    correlation = ((cross - sum4 * sum6 / count) / math.sqrt(variance4 * variance6)
                   if variance4 > 0.0 and variance6 > 0.0 else None)
    return {'rows': count, 'weight_depth4': weight4, 'weight_depth6': weight6,
            'depth4_rmse': math.sqrt(square4 / count),
            'depth6_rmse': math.sqrt(square6 / count),
            'blend_rmse': math.sqrt(blend_mse),
            'gain_vs_best_single': math.sqrt(min(square4, square6) / count) - math.sqrt(blend_mse),
            'error_correlation': max(-1.0, min(1.0, correlation)) if correlation is not None else None,
            'depth4_better_fraction': wins4 / count,
            'depth6_better_fraction': wins6 / count,
            'equal_error_fraction': (count - wins4 - wins6) / count,
            'opposite_error_fraction': opposite / count}


def tune_blend(sc, training_rdd, folder, directory, timings):
    from pyspark import StorageLevel

    start = time.perf_counter()
    fit_rows = training_rdd.filter(lambda row: not is_internal_validation(row)).persist(StorageLevel.MEMORY_AND_DISK)
    validation_rows = training_rdd.filter(is_internal_validation).persist(StorageLevel.MEMORY_AND_DISK)
    try:
        fit_count, validation_count = fit_rows.count(), validation_rows.count()
        if fit_count == 0 or validation_count == 0:
            raise ValueError('Internal train/validation split is empty; use a larger training dataset')
        print('Internal split: train={}, validation={}, fraction={}, seed={}'.format(
            fit_count, validation_count, INTERNAL_VALIDATION_FRACTION, SPLIT_SEED), flush=True)
        requests = validation_rows.zipWithIndex().map(lambda item: (item[1], item[0]))
        bundle = write_feature_bundle(sc, fit_rows, requests, folder, directory,
                                      'internal', timings)
        if len(bundle['labels']) != fit_count or len(bundle['actual']) != validation_count:
            raise ValueError('Internal feature counts do not match the split')
        predictions = fit_depth_models(bundle, 'internal', timings)
        statistics = (sc.parallelize([
            (actual, float(p4), float(p6))
            for actual, p4, p6 in zip(bundle['actual'], predictions[4], predictions[6])
        ], numSlices=DATA_PARTITIONS).map(blend_error_statistics)
            .fold((0, 0.0, 0.0, 0.0, 0.0, 0.0, 0, 0, 0), add_statistics))
        summary = blend_summary(statistics)
        summary['training_rows'] = fit_count
        summary['validation_fraction'] = INTERNAL_VALIDATION_FRACTION
        summary['split_seed'] = SPLIT_SEED
        print('Internal validation results:', json.dumps(summary, sort_keys=True), flush=True)
        print('Selected blend: {:.8f} * depth4 + {:.8f} * depth6'.format(
            summary['weight_depth4'], summary['weight_depth6']), flush=True)
        if summary['weight_depth4'] in (0.0, 1.0):
            print('The internal optimum uses a single component (endpoint weight).', flush=True)
        del bundle, predictions
    finally:
        fit_rows.unpersist(blocking=True)
        validation_rows.unpersist(blocking=True)
    gc.collect()
    elapsed(timings, 'internal_total_seconds', start)
    return summary


def combined_prediction_result(row, weight4):
    index, user_id, business_id, p4, p6 = row
    p4, p6 = bounded_prediction(p4), bounded_prediction(p6)
    return (index, user_id, business_id,
            bounded_prediction(weight4 * p4 + (1.0 - weight4) * p6), p4, p6)


def write_predictions(path, rows):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['user_id', 'business_id', 'prediction'])
        for row in rows.toLocalIterator(prefetchPartitions=False):
            writer.writerow(row[1:4])


def run_competition():
    start = time.perf_counter()
    from pyspark import SparkContext, StorageLevel
    import xgboost

    if len(sys.argv) != 4:
        raise ValueError('Usage: spark-submit competition_blend.py <folder_path> <test_file_name> <output_file_name>')
    folder, test_path, output_path = sys.argv[1:]
    diagnostics = os.environ.get('DSCI553_BLEND_DIAGNOSTICS') == '1'
    timings = {}
    sc = SparkContext(appName='DSCI553_Competition_Blend')
    sc.setLogLevel('ERROR')
    try:
        versions = {'python': sys.version.split()[0], 'spark': sc.version,
                    'xgboost': xgboost.__version__}
        print('Python version:', versions['python'], flush=True)
        print('Spark version:', versions['spark'], flush=True)
        print('XGBoost version:', versions['xgboost'], flush=True)
        train = read_pairs(sc, os.path.join(folder, 'yelp_train.csv'), True).persist(StorageLevel.MEMORY_AND_DISK)
        # parse_test_row discards any third column before feature construction.
        test = (read_pairs(sc, test_path).zipWithIndex().map(lambda item: (item[1], item[0]))
                .persist(StorageLevel.MEMORY_AND_DISK))
        print('Training partitions:', train.getNumPartitions(), flush=True)
        print('Test partitions:', test.getNumPartitions(), flush=True)
        with tempfile.TemporaryDirectory(prefix='competition_blend_') as directory:
            internal = tune_blend(sc, train, folder, directory, timings)
            weight4 = internal['weight_depth4']
            full_start = time.perf_counter()
            print('Rebuilding histories on the COMPLETE training set...', flush=True)
            bundle = write_feature_bundle(sc, train, test, folder, directory, 'full', timings)
            training_count = len(bundle['labels'])
            if training_count != internal['training_rows'] + internal['rows']:
                raise ValueError('Final refit must use the complete training set')
            train.unpersist(blocking=True)
            test.unpersist(blocking=True)
            predictions = fit_depth_models(bundle, 'full', timings)
            indexed_pairs = bundle['indexed_pairs']
            count = len(indexed_pairs)
            rows = sc.parallelize([
                (index, pair[0], pair[1], float(p4), float(p6))
                for (index, pair), p4, p6 in zip(indexed_pairs, predictions[4], predictions[6])
            ], numSlices=DATA_PARTITIONS).map(
                lambda row: combined_prediction_result(row, weight4)
            ).persist(StorageLevel.MEMORY_AND_DISK)
            del bundle, predictions, indexed_pairs
            gc.collect()
            write_start = time.perf_counter()
            write_predictions(output_path, rows)
            if diagnostics:
                stem = os.path.splitext(output_path)[0]
                for depth, column in ((4, 4), (6, 5)):
                    component = rows.map(lambda row, column=column: row[:3] + (row[column],))
                    write_predictions(stem + '.depth{}.csv'.format(depth), component)
            elapsed(timings, 'prediction_output_seconds', write_start)
            elapsed(timings, 'full_refit_and_prediction_seconds', full_start)
            evaluation_start = time.perf_counter()
            evaluate_predictions(sc, test_path, rows.map(lambda row: row[:4]), count)
            elapsed(timings, 'external_evaluation_seconds', evaluation_start)
            rows.unpersist(blocking=True)
            print('Model: XGBoost depth 4 + depth 6', flush=True)
            print('Feature count:', len(FEATURE_NAMES), flush=True)
            print('Final training rows:', training_count, flush=True)
            print('Number of predictions:', count, flush=True)
    finally:
        stop_start = time.perf_counter()
        sc.stop()
        elapsed(timings, 'spark_stop_seconds', stop_start)
    elapsed(timings, 'total_seconds', start)
    # Stage totals include their child stages; do not add these values together.
    print('Timing summary seconds:', json.dumps(timings, sort_keys=True), flush=True)
    if diagnostics:
        report = {'internal_validation': internal, 'timings_seconds': timings,
                  'training_rows': training_count, 'prediction_rows': count,
                  'feature_count': len(FEATURE_NAMES), 'trees_per_model': NUM_TREES,
                  'depths': list(MODEL_DEPTHS), 'clipping': 'clip components before blending',
                  'versions': versions}
        with open(os.path.splitext(output_path)[0] + '.metrics.json', 'w') as f:
            json.dump(report, f, indent=2, sort_keys=True, allow_nan=False)
    print('Duration:', timings['total_seconds'], flush=True)


if __name__ == '__main__':
    run_competition()

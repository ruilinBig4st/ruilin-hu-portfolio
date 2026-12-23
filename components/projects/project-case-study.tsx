import type { Project } from "@/types/portfolio";

export function ProjectCaseStudy({ study }: { study: NonNullable<Project["caseStudy"]> }) {
  return (
    <div className="space-y-12 border-t border-line py-10">
      <section aria-labelledby="research-question">
        <p className="text-sm font-medium uppercase text-accent">Research Case Study</p>
        <h2 id="research-question" className="mt-3 text-2xl font-semibold text-white">{study.researchQuestion}</h2>
        <dl className="mt-7 grid grid-cols-2 gap-6 border-y border-line py-6 md:grid-cols-4">
          {study.metrics.map((metric) => <div key={metric.label}><dt className="text-sm text-muted">{metric.label}</dt><dd className="mt-2 text-2xl font-semibold text-white">{metric.value}</dd></div>)}
        </dl>
      </section>
      <section aria-labelledby="research-design">
        <h2 id="research-design" className="text-2xl font-semibold text-white">Research Design</h2>
        <ol className="mt-5 grid gap-x-8 md:grid-cols-2">
          {study.methods.map((method, i) => <li key={method.title} className="border-b border-line py-5"><p className="text-sm font-medium text-accent">0{i + 1}</p><h3 className="mt-2 font-semibold text-white">{method.title}</h3><p className="mt-2 text-sm leading-7 text-muted">{method.body}</p></li>)}
        </ol>
      </section>
      <section aria-labelledby="model-comparison">
        <h2 id="model-comparison" className="text-2xl font-semibold text-white">Model Comparison</h2>
        <div className="mt-5 overflow-x-auto rounded-md border border-line" role="region" aria-label="Model comparison table" tabIndex={0}>
          <table className="w-full text-left text-sm">
            <caption className="border-b border-line p-4 text-left text-muted">{study.table.caption}</caption>
            <thead className="bg-white/5 text-white"><tr>{study.table.columns.map(c => <th key={c} scope="col" className="whitespace-nowrap px-4 py-3 font-medium">{c}</th>)}</tr></thead>
            <tbody>{study.table.rows.map(row => <tr key={row[0]} className="border-t border-line">{row.map((cell, i) => i === 0 ? <th key={i} scope="row" className="px-4 py-4 font-medium text-steel">{cell}</th> : <td key={i} className="whitespace-nowrap px-4 py-4 tabular-nums text-muted">{cell}</td>)}</tr>)}</tbody>
          </table>
        </div>
        <p className="mt-3 text-sm leading-6 text-muted">{study.table.note}</p>
      </section>
      <section aria-labelledby="key-findings">
        <h2 id="key-findings" className="text-2xl font-semibold text-white">What the Results Mean</h2>
        <div className="mt-3">{study.findings.map(f => <article key={f.title} className="border-b border-line py-5"><h3 className="text-lg font-semibold text-steel">{f.title}</h3><p className="mt-2 max-w-4xl text-sm leading-7 text-muted">{f.body}</p></article>)}</div>
      </section>
      <section aria-labelledby="final-report">
        <h2 id="final-report" className="text-2xl font-semibold text-white">Final Submitted Report</h2>
        <p className="mt-3 text-sm leading-7 text-muted">{study.reportNote}</p>
        <a href={study.reportUrl} target="_blank" rel="noreferrer" className="focus-ring mt-4 inline-flex rounded-md border border-line px-4 py-3 text-sm font-medium text-accent hover:border-accent">Open Report PDF</a>
        <details className="mt-5 border-y border-line py-4">
          <summary className="focus-ring cursor-pointer font-medium text-steel">Read the 33-page report</summary>
          <iframe src={study.reportUrl} title="Final underemployment research report, public copy" loading="lazy" className="mt-5 h-[65vh] min-h-[360px] w-full rounded-md border border-line bg-white" />
        </details>
      </section>
    </div>
  );
}

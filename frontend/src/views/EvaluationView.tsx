import { Check, ChevronLeft, ChevronRight, CircleSlash, Contrast, X } from "lucide-react";
import { useEffect, useState } from "react";
import { api, type Evaluation, type EvaluationCase, type Verdict } from "../api";
import { AnswerText, SourceList } from "../components/Answer";
import { Button, ErrorMessage, PageTitle, Waiting } from "../components/ui";

const VERDICTS: Record<Verdict, { label: string; icon: typeof Check; tone: string }> = {
  juste: { label: "Juste", icon: Check, tone: "bg-cloth-pale text-cloth" },
  incomplete: { label: "Incomplète", icon: Contrast, tone: "bg-ochre-pale text-ochre" },
  fausse: { label: "Fausse", icon: X, tone: "bg-label text-white" },
  sans_reponse: { label: "Aucune réponse", icon: CircleSlash, tone: "bg-desk text-soft" },
};

export function EvaluationView({ active, onReplay }: { active: boolean; onReplay: (question: string) => void }) {
  const [data, setData] = useState<Evaluation | null>(null);
  const [error, setError] = useState("");
  const [selected, setSelected] = useState(0);

  useEffect(() => {
    if (!active || data) return;
    let ignored = false;
    api.evaluation().then(
      (loaded) => !ignored && setData(loaded),
      (cause: Error) => !ignored && setError(cause.message),
    );
    return () => void (ignored = true);
  }, [active, data]);

  const current = data?.cas[selected];
  return (
    <>
      <PageTitle title="Dix questions difficiles, deux modèles">
        Gemini 3.8 Flash est le modèle retenu. Un petit modèle local a aussi été essayé, pour garder les questions sur place :
        il ne suffit pas. Les réponses sont reproduites telles quelles, et aucun juriste n'a relu l'avis porté sur chacune.
      </PageTitle>
      {error ? <ErrorMessage>{error}</ErrorMessage> : !data || !current ? active && <Waiting>Chargement…</Waiting> : (
        <>
          <Matrix data={data} selected={selected} onSelect={setSelected} />
          <Case
            key={selected}
            item={current}
            number={selected + 1}
            models={data.modeles}
            onReplay={() => onReplay(current.question)}
            onPrevious={selected > 0 ? () => setSelected(selected - 1) : undefined}
            onNext={selected < data.cas.length - 1 ? () => setSelected(selected + 1) : undefined}
          />
        </>
      )}
    </>
  );
}

/** Une ligne par modèle, une colonne par question : la forme d'ensemble se lit d'un coup d'œil. */
function Matrix({ data, selected, onSelect }: { data: Evaluation; selected: number; onSelect: (i: number) => void }) {
  const count = (model: number, verdict: Verdict) =>
    data.cas.filter((c) => c.reponses[model]?.verdict === verdict).length;
  return (
    <section aria-label="Résultats par question" className="rounded-lg bg-white p-4 shadow-sm ring-1 ring-rule sm:p-6">
      <div className="overflow-x-auto">
        <table className="w-full border-separate border-spacing-0.5 text-center sm:border-spacing-1">
          <thead>
            <tr>
              <td />
              {data.cas.map((c, i) => (
                <th key={i} scope="col" className="p-0 font-normal">
                  <button
                    type="button"
                    title={c.question}
                    aria-label={`Question ${i + 1} : ${c.question}`}
                    aria-pressed={i === selected}
                    onClick={() => onSelect(i)}
                    className="w-full min-w-6 rounded text-sm sm:min-w-9 sm:text-base py-1 text-soft tabular-nums hover:bg-cloth-pale aria-pressed:bg-cloth
                      aria-pressed:font-semibold aria-pressed:text-white"
                  >
                    {i + 1}
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.modeles.map((name, model) => (
              <tr key={name}>
                <th scope="row" className="pr-1 text-left text-sm leading-tight font-semibold sm:pr-4 sm:text-base sm:leading-normal
                  sm:whitespace-nowrap">
                  {name}
                  <span className="block text-sm font-normal text-soft">{count(model, "juste")} justes sur {data.cas.length}</span>
                </th>
                {data.cas.map((c, i) => {
                  const { label, icon: Icon, tone } = VERDICTS[c.reponses[model]!.verdict];
                  return (
                    <td key={i} onClick={() => onSelect(i)} className={`h-12 cursor-pointer rounded ${tone}
                      ${i === selected ? "ring-2 ring-cloth" : ""}`}>
                      <Icon size={18} className="mx-auto" aria-hidden />
                      <span className="sr-only">{label}</span>
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <ul className="mt-4 flex flex-wrap gap-x-6 gap-y-2 text-[0.9375rem] text-soft" aria-label="Légende">
        {Object.values(VERDICTS).map(({ label, icon: Icon, tone }) => (
          <li key={label} className="flex items-center gap-2">
            <span className={`grid size-6 place-items-center rounded ${tone}`}><Icon size={14} aria-hidden /></span> {label}
          </li>
        ))}
      </ul>
    </section>
  );
}

function Case({ item, number, models, onReplay, onPrevious, onNext }: {
  item: EvaluationCase;
  number: number;
  models: string[];
  onReplay: () => void;
  onPrevious?: () => void;
  onNext?: () => void;
}) {
  return (
    <section aria-labelledby="case-title" className="mt-8">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <h2 id="case-title" className="max-w-[60ch] text-2xl leading-snug">{number}. {item.question}</h2>
        <div className="flex gap-2">
          <Button aria-label="Question précédente" disabled={!onPrevious} onClick={onPrevious} className="px-2.5">
            <ChevronLeft size={20} aria-hidden />
          </Button>
          <Button aria-label="Question suivante" disabled={!onNext} onClick={onNext} className="px-2.5">
            <ChevronRight size={20} aria-hidden />
          </Button>
        </div>
      </div>

      <div className="my-6 border-l-4 border-cloth-soft pl-5">
        <h3 className="mb-1 text-lg">Réponse attendue</h3>
        <AnswerText text={item.attendu} panel="attendu" />
        <div className="mt-4 flex flex-wrap items-center gap-x-4 gap-y-2">
          <Button onClick={onReplay}>Poser cette question à l'outil</Button>
          <span className="text-[0.9375rem] text-soft">La nouvelle réponse peut différer de celles-ci.</span>
        </div>
      </div>

      <div className="grid items-start gap-6 xl:grid-cols-2">
        {item.reponses.map((reply, i) => {
          const { label, icon: Icon, tone } = VERDICTS[reply.verdict];
          return (
            <article key={i} className="rounded-lg bg-white shadow-sm ring-1 ring-rule">
              <header className="border-b border-rule px-5 py-4 sm:px-7">
                <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
                  <h3 className="text-xl">{models[i]}</h3>
                  <span className={`inline-flex items-center gap-1.5 rounded px-2 py-0.5 text-[0.9375rem] font-semibold ${tone}`}>
                    <Icon size={16} aria-hidden /> {label}
                  </span>
                  <span className="ml-auto text-[0.9375rem] text-soft">{reply.secondes} s</span>
                </div>
                <p className="mt-1 text-soft">{reply.avis}</p>
              </header>
              <div className="px-5 py-6 sm:px-7"><AnswerText text={reply.texte} panel={`cas-${i}`} /></div>
              {reply.sources.length > 0 && (
                <footer className="border-t border-rule px-3 py-4 sm:px-5">
                  <h4 className="mb-1 px-2 font-semibold">Sources</h4>
                  <SourceList sources={reply.sources} panel={`cas-${i}`} />
                </footer>
              )}
            </article>
          );
        })}
      </div>

      <details className="mt-6">
        <summary className="font-semibold text-cloth-soft">Voir les {item.documents.length} textes donnés aux modèles</summary>
        <p className="my-3 max-w-[70ch] text-soft">Question reformulée par Gemini avant la recherche : {item.termes}.</p>
        <SourceList sources={item.documents} panel="textes" />
      </details>
    </section>
  );
}

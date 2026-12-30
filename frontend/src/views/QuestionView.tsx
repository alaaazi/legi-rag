import { Search, SendHorizontal } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { api, type Audience, type Model, type Reply, type Source } from "../api";
import { AnswerText, SourceList, sourceName } from "../components/Answer";
import { Button, CopyButton, ErrorMessage, PageTitle, Waiting } from "../components/ui";

const EXAMPLES = [
  "Quel est le délai d'appel en matière contentieuse ?",
  "Mon propriétaire peut-il garder le dépôt de garantie ?",
  "Que dit l'article 9 du code civil ?",
];
const AUDIENCES: [Audience, string][] = [["professionnel", "Magistrat ou greffier"], ["justiciable", "Justiciable"]];

type ModelChoice = "first" | "second" | "both";
type Attempt = { model: string; seconds: number } & ({ reply: Reply } | { failure: string });
type Result = { question: string } & ({ found: Source[]; missing: string[] } | { attempts: Attempt[] });


export interface QuestionDraft {
  question: string;
  audience: Audience;
}

export function QuestionView({ draft, setDraft }: { draft: QuestionDraft; setDraft: (draft: QuestionDraft) => void }) {
  const { question, audience } = draft;
  const setQuestion = (text: string) => setDraft({ ...draft, question: text });
  const [models, setModels] = useState<Model[]>([]);
  const [choice, setChoice] = useState<ModelChoice>("first");
  const [waiting, setWaiting] = useState("");
  const [error, setError] = useState("");
  const [results, setResults] = useState<Result[]>([]); // le plus récent d'abord ; oubliés avec l'onglet
  const [shown, setShown] = useState(0);
  const request = useRef<AbortController | null>(null);
  const output = useRef<HTMLDivElement>(null);
  const result = waiting ? undefined : results[shown];

  // Sans la liste, le modèle par défaut répond.
  useEffect(() => void api.models().then(setModels, () => {}), []);

  async function run(message: string, task: (signal: AbortSignal) => Promise<Result>) {
    const controller = (request.current = new AbortController());
    setError("");
    setWaiting(message);
    try {
      const latest = await task(controller.signal);
      setResults((previous) => [latest, ...previous].slice(0, 10));
      setShown(0);
      requestAnimationFrame(() => output.current?.scrollIntoView({ block: "start" }));
    } catch (cause) {
      if (!controller.signal.aborted) setError((cause as Error).message);
    } finally {
      setWaiting("");
    }
  }

  const search = () => run("Recherche des textes et des décisions…", async (signal) => {
    const { resultats, references_absentes } = await api.search(question.trim(), signal);
    return { question, found: resultats, missing: references_absentes };
  });

  /** Deux modèles reçoivent la même question. La panne de l'un n'empêche pas de lire l'autre. */
  const ask = () => run("Recherche, rédaction et contrôle des citations. Un modèle local peut prendre une minute.", async (signal) => {
    const chosen = choice === "both" ? [false, true] : [choice === "second"];
    const attempts = await Promise.all(chosen.map(async (second): Promise<Attempt> => {
      const started = performance.now();
      const seconds = () => Math.round((performance.now() - started) / 1000);
      try {
        const reply = await api.ask(question.trim(), audience, second, signal);
        return { model: reply.modele, seconds: seconds(), reply };
      } catch (cause) {
        if (signal.aborted || chosen.length === 1) throw cause;
        return { model: models[second ? 1 : 0]?.nom ?? "", seconds: seconds(), failure: (cause as Error).message };
      }
    }));
    return { question, attempts };
  });

  const chosenModels = choice === "both" ? models : models.slice(choice === "second" ? 1 : 0).slice(0, 1);
  const leaves = chosenModels.some((model) => model.externe);
  const ready = question.trim().length >= 3 && !waiting;
  return (
    <>
      <PageTitle title="Poser une question de droit">
        La réponse s'appuie uniquement sur les textes et les décisions trouvés. Si rien ne répond à la question, l'outil le
        dit. Ne saisissez pas de données nominatives.
      </PageTitle>

      <form
        onSubmit={(event) => {
          event.preventDefault();
          if (ready) void ask();
        }}
        className="rounded-lg bg-white shadow-sm ring-1 ring-rule focus-within:ring-2 focus-within:ring-cloth-soft"
      >
        <label htmlFor="question" className="block px-5 pt-4 font-semibold sm:px-8">Votre question</label>
        <textarea
          id="question"
          rows={3}
          required
          maxLength={2000}
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter" && (event.ctrlKey || event.metaKey) && ready) void ask();
          }}
          placeholder="Décrivez la situation, ou nommez un article."
          className="block w-full resize-y bg-transparent px-5 py-2 font-serif text-xl leading-relaxed placeholder:text-soft
            focus:outline-none sm:px-8"
        />
        {!question && (
          <ul aria-label="Exemples" className="flex flex-wrap gap-2 px-5 pb-4 sm:px-8">
            {EXAMPLES.map((example) => (
              <li key={example}>
                <button
                  type="button"
                  onClick={() => setQuestion(example)}
                  className="rounded-md bg-desk px-3 py-1.5 text-left text-[0.9375rem] hover:bg-cloth-pale"
                >
                  {example}
                </button>
              </li>
            ))}
          </ul>
        )}
        <div className="flex flex-wrap items-end gap-x-6 gap-y-4 border-t border-rule px-5 py-4 sm:px-8">
          <fieldset>
            <legend className="mb-1 text-sm text-soft">Rédiger pour</legend>
            <div className="flex rounded-md bg-desk p-1">
              {AUDIENCES.map(([value, name]) => (
                <label
                  key={value}
                  className="rounded px-3 py-1 has-checked:bg-white has-checked:font-semibold has-checked:shadow-sm
                    has-focus-visible:outline-2 has-focus-visible:outline-cloth-soft"
                >
                  <input type="radio" name="audience" className="sr-only" checked={audience === value}
                    onChange={() => setDraft({ question, audience: value })} />
                  {name}
                </label>
              ))}
            </div>
          </fieldset>
          {models.length > 1 && (
            <label className="max-w-full">
              <span className="mb-1 block text-sm text-soft">Rédigé par</span>
              <select
                value={choice}
                onChange={(event) => setChoice(event.target.value as ModelChoice)}
                className="max-w-full rounded-md border border-rule sm:max-w-56 bg-white px-3 py-2"
              >
                <option value="first">{models[0]!.nom}</option>
                <option value="second">{models[1]!.nom}</option>
                <option value="both">Les deux, pour comparer</option>
              </select>
            </label>
          )}
          <div className="flex flex-wrap gap-3 lg:ml-auto">
            <Button onClick={search} disabled={!ready}><Search size={18} aria-hidden /> Chercher les textes</Button>
            <Button type="submit" variant="primary" disabled={!ready}>
              <SendHorizontal size={18} aria-hidden /> Rédiger une réponse
            </Button>
          </div>
          {chosenModels.length > 0 && (
            <p className={`w-full text-[0.9375rem] ${leaves ? "text-ochre" : "text-soft"}`}>
              {leaves
                ? "Pour rédiger la réponse, la question sera envoyée à un service extérieur."
                : "La question reste sur ce serveur."}
            </p>
          )}
        </div>
      </form>

      <div ref={output} className="mt-6 grid scroll-mt-6 gap-6">
        {waiting && <Waiting onStop={() => request.current?.abort()}>{waiting}</Waiting>}
        {error && <ErrorMessage>{error}</ErrorMessage>}
        {result && ("found" in result
          ? <Found sources={result.found} missing={result.missing} />
          : result.attempts.length > 1
          ? (
            <div className="grid items-start gap-6 xl:grid-cols-2">
              {result.attempts.map((attempt, i) => (
                <Attempted key={i} panel={`${i}`} attempt={attempt} question={result.question} titled />
              ))}
            </div>
          )
          : <Attempted panel="0" attempt={result.attempts[0]!} question={result.question} />)}
        {results.length > 1 && !waiting && (
          <nav aria-label="Questions précédentes">
            <h2 className="mb-2 text-xl">Questions posées depuis l'ouverture de la page</h2>
            <ul className="divide-y divide-rule border-y border-rule">
              {results.map((past, i) => (
                <li key={results.length - i}>
                  <button
                    type="button"
                    aria-current={i === shown ? "true" : undefined}
                    onClick={() => {
                      setShown(i);
                      setQuestion(past.question);
                      output.current?.scrollIntoView({ block: "start" });
                    }}
                    className="w-full px-2 py-2.5 text-left hover:bg-cloth-pale aria-[current]:font-semibold"
                  >
                    {past.question}
                  </button>
                </li>
              ))}
            </ul>
          </nav>
        )}
      </div>
    </>
  );
}

const Missing = ({ names }: { names: string[] }) =>
  names.length > 0 && (
    <p className="mb-4 rounded-md bg-ochre-pale px-4 py-2 text-ochre">Absent de la base : {names.join(", ")}.</p>
  );

function Found({ sources, missing }: { sources: Source[]; missing: string[] }) {
  return (
    <section className="rounded-lg bg-white px-5 py-6 shadow-sm ring-1 ring-rule sm:px-8">
      <h2 className="mb-3 text-2xl">{sources.length ? "Textes et décisions trouvés" : "Aucun texte trouvé"}</h2>
      <Missing names={missing} />
      <SourceList sources={sources} panel="search" />
    </section>
  );
}

/** Une réponse et ses sources : côte à côte quand elle est seule, l'une sous l'autre pour comparer deux modèles. */
function Attempted({ attempt, question, panel, titled = false }: {
  attempt: Attempt;
  question: string;
  panel: string;
  titled?: boolean;
}) {
  const reply = "reply" in attempt ? attempt.reply : null;
  const copy = reply && [
    question,
    reply.answer,
    reply.sources.map((s) => `[${s.n}] ${sourceName(s)} ${s.url}`).join("\n"),
  ].join("\n\n");
  return (
    <section
      aria-label={`Réponse de ${attempt.model}`}
      className={`rounded-lg bg-white shadow-sm ring-1 ring-rule ${
        !titled && reply?.sources.length ? "lg:grid lg:grid-cols-[minmax(0,1fr)_21rem]" : ""
      }`}
    >
      <div className="px-5 py-6 sm:px-8 sm:py-8">
        <p className="mb-4 text-[0.9375rem] text-soft">
          <strong className="text-ink">{attempt.model}</strong>, en {attempt.seconds} s
        </p>
        {!reply ? <ErrorMessage>{"failure" in attempt ? attempt.failure : ""}</ErrorMessage> : (
          <>
            <Missing names={reply.references_absentes} />
            <AnswerText text={reply.answer} panel={panel} />
            {reply.statut === "repondu" && copy && (
              <div className="mt-8 grid justify-items-start gap-4 border-t border-rule pt-4 text-[0.9375rem] text-soft">
                <p className="max-w-[70ch]">
                  Le programme a contrôlé que les articles, dates, durées, montants et longues citations figurent dans les sources
                  ou dans votre question. Il ne calcule pas les délais et ne contrôle pas le raisonnement : lisez les sources.
                </p>
                <CopyButton text={copy}>Copier la réponse et ses sources</CopyButton>
              </div>
            )}
          </>
        )}
      </div>
      {!!reply?.sources.length && (
        <aside className={`border-t border-rule px-3 py-6 sm:px-6 ${titled ? "" : "lg:border-t-0 lg:border-l"}`}>
          <h2 className="mb-3 px-2 text-xl">Sources</h2>
          <SourceList sources={reply.sources} panel={panel} />
        </aside>
      )}
    </section>
  );
}

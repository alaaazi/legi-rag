import { ClipboardList, FileCheck, MessageCircleQuestionMark } from "lucide-react";
import { useState, useSyncExternalStore } from "react";
import { KeyDialog } from "./components/KeyDialog";
import { CheckView } from "./views/CheckView";
import { EvaluationView } from "./views/EvaluationView";
import { type QuestionDraft, QuestionView } from "./views/QuestionView";

const VIEWS = [
  { id: "verifier", label: "Vérifier un projet", icon: FileCheck },
  { id: "question", label: "Poser une question", icon: MessageCircleQuestionMark },
  { id: "resultats", label: "Évaluation", icon: ClipboardList },
] as const;

type ViewId = (typeof VIEWS)[number]["id"];

function useView(): ViewId {
  const hash = useSyncExternalStore(
    (changed) => {
      addEventListener("hashchange", changed);
      return () => removeEventListener("hashchange", changed);
    },
    () => location.hash.slice(1),
  );
  return VIEWS.find(({ id }) => id === hash)?.id ?? "verifier";
}

export function App() {
  const view = useView();
  const [draft, setDraft] = useState<QuestionDraft>({ question: "", audience: "professionnel" });

  /** Prépare la question dans l'autre vue. Rien ne part sans un clic : un modèle extérieur est payant. */
  const replay = (question: string) => {
    setDraft({ question, audience: "justiciable" });
    location.hash = "question";
    scrollTo({ top: 0 });
  };

  return (
    <div className="min-h-dvh lg:grid lg:grid-cols-[15rem_minmax(0,1fr)]">
      <a
        href="#contenu"
        onClick={(event) => {
          event.preventDefault();
          document.getElementById("contenu")?.focus();
        }}
        className="sr-only z-20 rounded-md bg-white px-4 py-2 focus:not-sr-only focus:fixed focus:top-2 focus:left-2"
      >
        Aller au contenu
      </a>

      <div className="bg-cloth text-white print:hidden lg:sticky lg:top-0 lg:flex lg:h-dvh lg:flex-col">
        {/* L'étiquette collée sur la couverture d'un registre. */}
        <p className="hidden w-32 border-b-4 border-label bg-white px-4 pt-10 pb-3 font-serif text-2xl
          font-semibold text-ink lg:ml-6 lg:block">
          LégiRAG
        </p>
        <nav aria-label="Outils" className="flex lg:mt-8 lg:flex-col lg:gap-1 lg:px-3">
          {VIEWS.map(({ id, label, icon: Icon }) => (
            <a
              key={id}
              href={`#${id}`}
              aria-current={id === view ? "page" : undefined}
              className="flex flex-1 flex-col items-center gap-1 border-b-4 border-transparent px-2 pt-3 pb-2 text-center
                text-sm leading-tight text-white/80 hover:text-white focus-visible:outline-white
                aria-[current]:border-white aria-[current]:font-semibold aria-[current]:text-white
                lg:flex-none lg:flex-row lg:gap-3 lg:rounded-md lg:border-0 lg:px-3 lg:py-2.5 lg:text-left lg:text-base
                lg:hover:bg-white/10 lg:aria-[current]:bg-white/15"
            >
              <Icon size={20} className="shrink-0" aria-hidden />
              {label}
            </a>
          ))}
        </nav>
        <p className="mt-auto hidden p-6 text-sm leading-normal text-white/75 lg:block"><Notice /></p>
      </div>

      <main id="contenu" tabIndex={-1} className="mx-auto w-full max-w-[82rem] px-4 py-6 focus:outline-none sm:px-8 lg:py-10">
        {/* Les vues restent en place : changer d'onglet ne perd ni le projet, ni la réponse. */}
        <div hidden={view !== "verifier"}><CheckView /></div>
        <div hidden={view !== "question"}><QuestionView draft={draft} setDraft={setDraft} /></div>
        <div hidden={view !== "resultats"}><EvaluationView active={view === "resultats"} onReplay={replay} /></div>
        <p className="mt-12 text-sm text-soft lg:hidden"><Notice /></p>
      </main>
      <KeyDialog />
    </div>
  );
}

const Notice = () => (
  <>
    Données Légifrance / DILA, Licence Ouverte 2.0. Outil indépendant, sans caractère officiel. Il ne remplace pas la
    lecture des textes et ne donne pas de conseil juridique.
  </>
);

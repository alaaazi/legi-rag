import { FileText, FileUp, LockKeyhole } from "lucide-react";
import { type DragEvent, useRef, useState } from "react";
import { api, type Reference } from "../api";
import { Button, ErrorMessage, PageTitle, Waiting } from "../components/ui";
import { Report } from "./Report";

export function CheckView() {
  const [text, setText] = useState("");
  const [report, setReport] = useState<{ text: string; references: Reference[] } | null>(null);
  const [waiting, setWaiting] = useState("");
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);
  const picker = useRef<HTMLInputElement>(null);

  async function run(message: string, task: () => Promise<void>) {
    setError("");
    setWaiting(message);
    try {
      await task();
    } catch (cause) {
      setError((cause as Error).message);
    } finally {
      setWaiting("");
    }
  }

  async function check(draft: string) {
    setReport({ text: draft, references: await api.checkReferences(draft) });
    scrollTo({ top: 0 });
  }

  const open = (getFile: () => Blob | Promise<Blob>) => run("Lecture du document et recherche des références…", async () => {
    const draft = await api.documentText(await getFile());
    setText(draft);
    await check(draft);
  });

  function openFile(file: File | undefined) {
    if (!file || waiting) return;
    if (/\.docx$/i.test(file.name)) void open(() => file);
    else setError("Seuls les documents Word (.docx) peuvent être lus.");
  }

  const drop = {
    onDragOver: (event: DragEvent) => {
      if (!event.dataTransfer.types.includes("Files")) return;
      event.preventDefault();
      setDragging(true);
    },
    onDragLeave: () => setDragging(false),
    onDrop: (event: DragEvent) => {
      if (!event.dataTransfer.types.includes("Files")) return;
      event.preventDefault();
      setDragging(false);
      openFile(event.dataTransfer.files[0]);
    },
  };

  if (report) return <Report {...report} onEdit={() => setReport(null)} />;

  const submit = () => run("Recherche des références dans les textes en vigueur…", () => check(text));
  return (
    <div {...drop}>
      <PageTitle title="Vérifier un projet de décision">
        Chaque article et chaque pourvoi cité est recherché dans les textes en vigueur. Vous voyez aussitôt ce qui est
        introuvable, imprécis ou bientôt abrogé.
      </PageTitle>
      <form
        className="grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_18rem] xl:grid-cols-[minmax(0,1fr)_22rem]"
        onSubmit={(event) => {
          event.preventDefault();
          void submit();
        }}
      >
        <div className="rounded-lg bg-white shadow-sm ring-1 ring-rule focus-within:ring-2 focus-within:ring-cloth-soft">
          <label htmlFor="draft" className="block px-5 pt-4 font-semibold sm:px-8">Texte du projet</label>
          <textarea
            id="draft"
            required
            maxLength={500_000}
            value={text}
            onChange={(event) => setText(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && (event.ctrlKey || event.metaKey) && text.trim() && !waiting) void submit();
            }}
            placeholder="Collez ici le texte du projet."
            className="block min-h-[22rem] w-full resize-y bg-transparent px-5 py-3 font-serif text-lg leading-relaxed
              placeholder:text-soft focus:outline-none sm:px-8"
          />
          <div className="border-t border-rule px-5 py-4 sm:px-8">
            <Button type="submit" variant="primary" disabled={!text.trim() || !!waiting}>Vérifier les références</Button>
          </div>
        </div>

        <div className="grid gap-4">
          <button
            type="button"
            disabled={!!waiting}
            onClick={() => picker.current?.click()}
            className={`grid justify-items-center gap-2 rounded-lg border-2 border-dashed px-6 py-10 text-center
              transition-colors disabled:opacity-50
              ${dragging ? "border-cloth-soft bg-cloth-pale" : "border-soft/50 bg-white/60 hover:border-cloth-soft hover:bg-white"}`}
          >
            <FileUp size={32} strokeWidth={1.5} className="text-cloth-soft" aria-hidden />
            <span className="text-lg font-semibold">Ouvrir un document Word</span>
            <span className="text-soft">ou déposez-le ici</span>
          </button>
          <input
            ref={picker}
            type="file"
            accept=".docx"
            className="hidden"
            aria-label="Document Word"
            onChange={(event) => {
              openFile(event.target.files?.[0]);
              event.target.value = ""; // permet de rouvrir le même fichier après une correction
            }}
          />
          <Button
            disabled={!!waiting}
            onClick={() => open(async () => (await fetch("/web/projet-fictif.docx")).blob())}
          >
            <FileText size={18} aria-hidden /> Essayer avec un projet fictif
          </Button>
          <p className="flex gap-3 text-[0.9375rem] text-soft">
            <LockKeyhole size={20} className="mt-0.5 shrink-0 text-cloth-soft" aria-hidden />
            Ce contrôle ne fait appel à aucune intelligence artificielle. Le projet n'est ni enregistré, ni transmis à un
            service extérieur.
          </p>
        </div>
        <div className="empty:hidden lg:col-span-2">
          {waiting && <Waiting>{waiting}</Waiting>}
          {error && <ErrorMessage>{error}</ErrorMessage>}
        </div>
      </form>
    </div>
  );
}

import type { ReactNode } from "react";
import type { Source } from "../api";
import { type Inline, parseAnswer, typography } from "../answer";
import { LegifranceLink } from "./ui";

export const sourceName = (s: Source) => (s.article ? `${s.texte}, article ${s.article}` : s.texte);

function render(content: Inline[], panel: string): ReactNode[] {
  return content.map((piece, i) => {
    if (typeof piece === "string") return typography(piece);
    if ("cite" in piece) {
      const target = `source-${panel}-${piece.cite}`;
      return (
        <a
          key={i}
          href={`#${target}`}
          aria-label={`source ${piece.cite}`}
          onClick={(event) => {
            event.preventDefault(); // l'adresse de la page désigne une vue, pas une source
            const item = document.getElementById(target);
            item?.scrollIntoView({ block: "nearest" });
            item?.focus({ preventScroll: true });
          }}
          className="mx-0.5 inline-block rounded bg-cloth-pale px-1.5 font-sans text-[0.8em] font-semibold
            text-cloth no-underline hover:bg-cloth hover:text-white"
        >
          {piece.cite}
        </a>
      );
    }
    const Tag = piece.mark;
    return <Tag key={i}>{render(piece.children, panel)}</Tag>;
  });
}

/** `panel` distingue les renvois quand plusieurs réponses sont à l'écran. */
export function AnswerText({ text, panel }: { text: string; panel: string }) {
  return (
    <div className="grid gap-4 font-serif text-lg leading-relaxed wrap-anywhere">
      {parseAnswer(text).map((block, i) =>
        block.kind === "paragraph" ? <p key={i} className="max-w-[68ch]">{render(block.content, panel)}</p> : (
          <ul key={i} className="grid max-w-[68ch] list-disc gap-2 pl-6 marker:text-soft">
            {block.items.map((item, j) => <li key={j}>{render(item, panel)}</li>)}
          </ul>
        ),
      )}
    </div>
  );
}

export function SourceList({ sources, panel }: { sources: Source[]; panel: string }) {
  return (
    <ol className="grid gap-1">
      {sources.map((source) => (
        <li
          key={source.n}
          id={`source-${panel}-${source.n}`}
          tabIndex={-1}
          className="grid grid-cols-[2rem_minmax(0,1fr)] rounded-md px-2 py-2 focus:bg-cloth-pale focus:outline-none"
        >
          <span className="font-semibold text-cloth-soft tabular-nums">{source.n}</span>
          <div>
            <LegifranceLink url={source.url}>{sourceName(source)}</LegifranceLink>
            {source.extrait && (
              <details className="mt-1 text-[0.9375rem]">
                <summary className="text-soft hover:text-ink">Lire l'extrait</summary>
                <p className="mt-2 border-l-2 border-rule pl-3 font-serif whitespace-pre-line">{source.extrait}</p>
              </details>
            )}
          </div>
        </li>
      ))}
    </ol>
  );
}

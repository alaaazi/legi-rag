import { ArrowLeft, Check, CircleHelp, TriangleAlert } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { typography } from "../answer";
import type { Reference } from "../api";
import { Button, CopyButton, LegifranceLink } from "../components/ui";
import { annotate, type Group, groupOf, referenceName, referenceVerdict } from "../references";

const GROUPS: { id: Group; title: string; advice: string; icon: typeof Check; tone: string }[] = [
  { id: "review", title: "À vérifier", advice: "", icon: TriangleAlert, tone: "text-label" },
  {
    id: "valid",
    title: "En vigueur",
    advice: "Un article peut avoir changé de contenu : comparez son début avec l'usage fait dans le projet.",
    icon: Check,
    tone: "text-cloth-soft",
  },
  {
    id: "unknown",
    title: "Hors de la base",
    advice: "L'outil ne connaît pas ces textes : il n'a rien contrôlé.",
    icon: CircleHelp,
    tone: "text-ochre",
  },
];

const MARKS: Record<Group, string> = {
  review: "bg-label-pale decoration-label decoration-2",
  valid: "decoration-cloth-soft/50",
  unknown: "decoration-ochre/60 decoration-dotted decoration-2",
};
const SELECTED: Record<Group, string> = {
  review: "bg-label text-white decoration-transparent",
  valid: "bg-cloth text-white decoration-transparent",
  unknown: "bg-ochre text-white decoration-transparent",
};

const plural = (n: number, word: string) => `${n} ${word}${n > 1 ? "s" : ""}`;

export function Report({ text, references, onEdit }: { text: string; references: Reference[]; onEdit: () => void }) {
  const [selected, setSelected] = useState<number | null>(null);
  const [done, setDone] = useState<ReadonlySet<number>>(new Set());
  const { paragraphs, unplaced } = useMemo(() => annotate(text, references), [text, references]);
  const title = useRef<HTMLHeadingElement>(null);
  useEffect(() => title.current?.focus({ preventScroll: true }), []);

  const ranks = [...references.keys()];
  const review = ranks.filter((rank) => references[rank]!.a_verifier);

  /** Le document et la liste se répondent : choisir d'un côté montre l'autre. */
  const select = (rank: number, show: "passage" | "card") => {
    setSelected(rank);
    const target = document.getElementById(`${show}-${rank}`);
    target?.closest("details")?.setAttribute("open", "");
    target?.scrollIntoView({ block: "center" });
  };
  const toggleDone = (rank: number) => {
    const next = new Set(done);
    if (!next.delete(rank)) next.add(rank);
    setDone(next);
  };

  return (
    <article>
      <div className="mb-6 flex flex-wrap items-center gap-3">
        <div className="mr-auto">
          <h1 ref={title} tabIndex={-1} className="text-3xl leading-tight focus:outline-none">
            {references.length === 0 ? "Aucune référence trouvée dans ce texte" : plural(references.length, "référence")}
            {references.length > 0 && (review.length ? `, ${review.length} à vérifier` : ", rien à vérifier")}
          </h1>
          {review.length > 0 && (
            <p className="text-soft" role="status">
              {done.size === review.length ? "Tous les points sont traités" : `Points traités : ${done.size} sur ${review.length}`}
            </p>
          )}
        </div>
        <div className="flex flex-wrap gap-3 print:hidden">
          {review.length > 0 && (
            <CopyButton text={review.map((rank) => {
              const r = references[rank]!;
              return `${referenceName(r)} : ${referenceVerdict(r)}`;
            }).join("\n")}>
              Copier les points
            </CopyButton>
          )}
          <Button onClick={onEdit}><ArrowLeft size={18} aria-hidden /> Modifier le texte</Button>
        </div>
      </div>

      <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_21rem] xl:grid-cols-[minmax(0,1fr)_24rem]">
        <div className="order-2 grid gap-4 rounded-lg bg-white px-5 py-8 font-serif text-lg leading-loose shadow-sm ring-1
          ring-rule sm:px-12 sm:py-12 lg:order-1">
          {paragraphs.map((segments, i) => (
            <p key={i} className="max-w-[68ch] wrap-anywhere">
              {segments.map((segment, j) => {
                const rank = segment.reference;
                if (rank === undefined) return typography(segment.text);
                const group = groupOf(references[rank]!);
                return (
                  <a
                    key={j}
                    id={`passage-${rank}`}
                    href={`#card-${rank}`}
                    onClick={(event) => {
                      event.preventDefault();
                      select(rank, "card");
                    }}
                    className={`rounded-sm box-decoration-clone px-0.5 underline underline-offset-4 transition-colors
                      ${selected === rank ? SELECTED[group] : `${MARKS[group]} hover:bg-cloth-pale`}`}
                  >
                    {typography(segment.text)}
                  </a>
                );
              })}
            </p>
          ))}
          {unplaced.length > 0 && (
            <p className="border-t border-rule pt-4 font-sans text-base text-soft">
              Références coupées par un saut de ligne, présentes seulement dans la liste :{" "}
              {unplaced.map((rank) => referenceName(references[rank]!)).join(" ; ")}.
            </p>
          )}
        </div>

        <aside aria-label="Références" className="order-1 grid gap-4 lg:sticky lg:top-6 lg:order-2 lg:max-h-[calc(100dvh-3rem)]
          lg:overflow-y-auto lg:pr-1 print:max-h-none">
          {GROUPS.map(({ id, title: heading, advice, icon: Icon, tone }) => {
            const members = ranks.filter((rank) => groupOf(references[rank]!) === id);
            if (!members.length) return null;
            return (
              <details
                key={id}
                open={id === "review" || window.matchMedia?.("(min-width: 64rem)").matches}
                className="rounded-lg bg-white shadow-sm ring-1 ring-rule"
              >
                <summary className={`flex items-center gap-2 px-4 py-3 font-semibold ${tone}`}>
                  <Icon size={20} aria-hidden /> {heading}
                  <span className="ml-auto tabular-nums">{members.length}</span>
                </summary>
                {advice && <p className="px-4 pb-3 text-sm text-soft">{advice}</p>}
                <ul className="divide-y divide-rule border-t border-rule">
                  {members.map((rank) => (
                    <Card
                      key={rank}
                      rank={rank}
                      reference={references[rank]!}
                      group={id}
                      selected={selected === rank}
                      done={done.has(rank)}
                      onSelect={() => select(rank, "passage")}
                      onDone={() => toggleDone(rank)}
                    />
                  ))}
                </ul>
              </details>
            );
          })}
        </aside>
      </div>
    </article>
  );
}

function Card({ rank, reference, group, selected, done, onSelect, onDone }: {
  rank: number;
  reference: Reference;
  group: Group;
  selected: boolean;
  done: boolean;
  onSelect: () => void;
  onDone: () => void;
}) {
  return (
    <li id={`card-${rank}`} className={`px-4 py-3 transition-colors ${selected ? "bg-cloth-pale" : ""} ${done ? "opacity-60" : ""}`}>
      <button type="button" onClick={onSelect} aria-pressed={selected} className="block w-full text-left">
        <span className={`font-semibold hover:underline ${done ? "line-through" : ""}`}>{referenceName(reference)}</span>
        {group === "review" && <span className="block text-label">{referenceVerdict(reference)}</span>}
        {reference.extrait && (
          <span className={`font-serif text-[0.9375rem] leading-snug text-soft ${selected ? "block" : "line-clamp-1"}`}>
            {typography(`« ${reference.extrait} »`)}
          </span>
        )}
      </button>
      {(group === "review" || selected) && (
        <div className="mt-2 flex flex-wrap items-center gap-x-5 gap-y-1 text-[0.9375rem]">
          {group === "review" && (
            <label className="flex items-center gap-2">
              <input type="checkbox" checked={done} onChange={onDone} className="size-4 accent-cloth" /> Traité
            </label>
          )}
          <LegifranceLink url={reference.url}>Lire l'article</LegifranceLink>
        </div>
      )}
    </li>
  );
}

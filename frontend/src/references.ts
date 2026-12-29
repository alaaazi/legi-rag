/** Relie chaque référence contrôlée à l'endroit du projet où elle est écrite. */
import type { Reference } from "./api";

const LABELS: Record<Reference["statut"], string> = {
  en_vigueur: "En vigueur",
  fin_programmee: "Fin de validité programmée",
  entree_en_vigueur_differee: "Pas encore en vigueur",
  introuvable: "Introuvable dans les textes en vigueur",
  texte_non_precise: "Code ou loi à préciser",
  texte_non_indexe: "Texte absent de la base",
  decision_trouvee: "Décision trouvée",
  decision_absente_de_la_base: "Décision absente de la base",
};

const frenchDates = (text: string) => text.replace(/(\d{4})-(\d\d)-(\d\d)/g, "$3/$2/$1");
export const capitalise = (text: string) => text.charAt(0).toUpperCase() + text.slice(1);
export const referenceName = (r: Reference) => capitalise(r.reference.replace(" — ", ", "));
export const referenceVerdict = (r: Reference) =>
  (LABELS[r.statut] ?? r.statut) + (r.detail ? `, ${frenchDates(r.detail)}` : "");

export type Group = "review" | "valid" | "unknown";

export function groupOf(r: Reference): Group {
  if (r.a_verifier) return "review";
  return r.statut === "en_vigueur" || r.statut === "decision_trouvee" ? "valid" : "unknown";
}

/** Un morceau de paragraphe. `reference` est le rang, dans la liste reçue, de la référence écrite à cet endroit. */
export interface Segment {
  text: string;
  reference?: number;
}

const normalise = (text: string) => text.normalize("NFC").replace(/\s+/g, " ").trim();
const squeeze = (text: string) => text.replace(/[\s.]/g, "").toUpperCase();

/** Position du passage signalé dans un paragraphe. Un pourvoi est cherché par son seul numéro. */
function locate(paragraph: string, passage: string): [start: number, length: number] {
  const number = /^n° (\d\d)-(\d\d)\.(\d{3})$/.exec(passage);
  if (!number) return [paragraph.indexOf(passage), passage.length];
  const match = new RegExp(`${number[1]}\\s?-\\s?${number[2]}\\s?[.\\s]?\\s?${number[3]}`).exec(paragraph);
  return match ? [match.index, match[0].length] : [-1, 0];
}

/** « articles L. 1232-1 et L. 1235-99 du code du travail » : chaque numéro mène à sa propre référence. */
function splitPassage(text: string, ranks: number[], references: Reference[]): Segment[] {
  const [first] = ranks;
  if (ranks.length === 1) return [{ text, reference: first }];
  const byNumber = new Map<string, number>();
  for (const rank of ranks) {
    const number = /^article (\S+)/.exec(references[rank]?.reference ?? "")?.[1];
    if (!number) return [{ text, reference: first }];
    byNumber.set(squeeze(number), rank);
  }
  const patterns = [...byNumber.keys()].map((number) =>
    [...number].map((c) => c.replace(/[-*+?^${}()|[\]\\]/g, "\\$&")).join("[\\s.]*"),
  );
  return text
    .split(new RegExp(`((?<![\\d-])(?:${patterns.join("|")})(?![\\d-]))`, "i"))
    .filter(Boolean)
    .map((piece) => ({ text: piece, reference: byNumber.get(squeeze(piece)) }));
}

/** Les paragraphes découpés, et les références qu'aucun paragraphe ne contient : rien ne doit être perdu. */
export function annotate(text: string, references: Reference[]): { paragraphs: Segment[][]; unplaced: number[] } {
  const remaining = new Set(references.keys());
  const paragraphs = text.split(/\n+/).map(normalise).filter(Boolean).map((paragraph) => {
    const places = new Map<number, { length: number; ranks: number[] }>();
    for (const rank of remaining) {
      const [start, length] = locate(paragraph, references[rank]!.passage);
      const place = places.get(start) ?? { length, ranks: [] };
      if (start < 0) continue;
      remaining.delete(rank);
      place.ranks.push(rank);
      places.set(start, place);
    }
    const segments: Segment[] = [];
    let cursor = 0;
    for (const [start, { length, ranks }] of [...places].sort(([a], [b]) => a - b)) {
      if (start < cursor) continue;
      if (start > cursor) segments.push({ text: paragraph.slice(cursor, start) });
      segments.push(...splitPassage(paragraph.slice(start, start + length), ranks, references));
      cursor = start + length;
    }
    if (cursor < paragraph.length) segments.push({ text: paragraph.slice(cursor) });
    return segments;
  });
  return { paragraphs, unplaced: [...remaining] };
}

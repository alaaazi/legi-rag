/** Les échanges avec l'API. Ces types suivent les modèles de `interfaces/api.py`. */

export type ReferenceStatus =
  | "en_vigueur"
  | "fin_programmee"
  | "entree_en_vigueur_differee"
  | "introuvable"
  | "texte_non_precise"
  | "texte_non_indexe"
  | "decision_trouvee"
  | "decision_absente_de_la_base";

export interface Reference {
  reference: string;
  statut: ReferenceStatus;
  a_verifier: boolean;
  passage: string;
  url: string | null;
  detail: string | null;
  extrait: string | null;
}

export interface Source {
  n: number;
  texte: string;
  article: string | null;
  url: string;
  extrait?: string;
}

export interface Model {
  nom: string;
  externe: boolean;
}

export type Audience = "professionnel" | "justiciable";

export interface Reply {
  modele: string;
  statut: string;
  answer: string;
  sources: Source[];
  references_absentes: string[];
}

export interface SearchResult {
  resultats: Source[];
  references_absentes: string[];
}

export type Verdict = "juste" | "incomplete" | "fausse" | "sans_reponse";

export interface EvaluationCase {
  question: string;
  attendu: string;
  termes: string;
  documents: Source[];
  reponses: { verdict: Verdict; avis: string; secondes: number; texte: string; sources: Source[] }[];
}

export interface Evaluation {
  modeles: string[];
  cas: EvaluationCase[];
}

const KEY = "legi-rag-key";
let askForKey: () => Promise<string | null> = () => Promise.resolve(null);
let pendingKey: Promise<string | null> | null = null; // deux appels simultanés partagent la même demande

/** La fenêtre de saisie de la clé s'enregistre ici ; elle rend `null` si la personne renonce. */
export function onKeyNeeded(ask: () => Promise<string | null>): void {
  askForKey = ask;
}

/** POST si `body` est donné, GET sinon. */
async function call<T>(path: string, body?: unknown, signal?: AbortSignal): Promise<T> {
  const isFile = body instanceof Blob;
  const headers: Record<string, string> = { "Content-Type": isFile ? "application/octet-stream" : "application/json" };
  const key = sessionStorage.getItem(KEY);
  if (key && /^[\x21-\x7e]+$/.test(key)) headers["X-API-Key"] = key;
  let response: Response;
  try {
    response = await fetch(path, {
      method: body === undefined ? "GET" : "POST",
      headers,
      signal,
      body: isFile ? body : JSON.stringify(body),
    });
  } catch (error) {
    if (signal?.aborted) throw error;
    throw new Error("Le serveur ne répond pas. Vérifiez qu'il est démarré, puis réessayez.");
  }
  if (response.status === 401) {
    sessionStorage.removeItem(KEY);
    pendingKey ??= askForKey().finally(() => (pendingKey = null));
    const given = await pendingKey;
    if (!given) throw new Error("Une clé d'accès est nécessaire pour utiliser ce serveur.");
    sessionStorage.setItem(KEY, given);
    return call(path, body, signal);
  }
  if (response.ok) return (await response.json()) as T;
  const { detail } = (await response.json().catch(() => ({}))) as { detail?: unknown };
  if (typeof detail === "string") throw new Error(`${detail.charAt(0).toUpperCase()}${detail.slice(1)}.`);
  if (response.status === 422) throw new Error("Demande refusée : le texte est vide, trop court ou trop long.");
  throw new Error(`Le serveur a rencontré une erreur (code ${response.status}). Réessayez plus tard.`);
}

export const api = {
  models: () => call<Model[]>("/modeles"),
  evaluation: () => call<Evaluation>("/web/evaluation.json"),
  documentText: async (file: Blob) => (await call<{ texte: string }>("/documents/texte", file)).texte,
  checkReferences: (texte: string) => call<Reference[]>("/references/verifier", { texte }),
  search: (question: string, signal: AbortSignal) => call<SearchResult>("/search", { question }, signal),
  ask: (question: string, profil: Audience, comparaison: boolean, signal: AbortSignal) =>
    call<Reply>("/ask", { question, profil, comparaison }, signal),
};

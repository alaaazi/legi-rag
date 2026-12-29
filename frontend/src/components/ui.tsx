import { ArrowUpRight, Check, Copy, LoaderCircle, Square, TriangleAlert } from "lucide-react";
import { type ComponentProps, type ReactNode, useEffect, useState } from "react";

const VARIANTS = {
  primary: "bg-cloth text-white hover:bg-cloth-soft disabled:opacity-50",
  secondary: "border border-rule bg-white text-ink hover:border-cloth-soft hover:bg-cloth-pale disabled:opacity-50",
};

export function Button({ variant = "secondary", className = "", ...props }: ComponentProps<"button"> & {
  variant?: keyof typeof VARIANTS;
}) {
  return (
    <button
      type="button"
      className={`inline-flex items-center justify-center gap-2 rounded-md px-4 py-2 font-medium transition-colors
        ${VARIANTS[variant]} ${className}`}
      {...props}
    />
  );
}

export function CopyButton({ text, children }: { text: string; children: ReactNode }) {
  const [state, setState] = useState<"idle" | "copied" | "refused">("idle");
  useEffect(() => {
    if (state === "idle") return;
    const timer = setTimeout(() => setState("idle"), 2000);
    return () => clearTimeout(timer);
  }, [state]);
  if (!navigator.clipboard) return null;
  const copy = () => navigator.clipboard.writeText(text).then(() => setState("copied"), () => setState("refused"));
  return (
    <Button onClick={copy}>
      {state === "copied" ? <Check size={18} aria-hidden /> : <Copy size={18} aria-hidden />}
      <span aria-live="polite">
        {state === "idle" ? children : state === "copied" ? "Copié" : "Copie refusée par le navigateur"}
      </span>
    </Button>
  );
}

/** Seule une adresse de Légifrance devient un lien. */
export function LegifranceLink({ url, children, className = "" }: {
  url: string | null;
  children: ReactNode;
  className?: string;
}) {
  if (!url?.startsWith("https://www.legifrance.gouv.fr/")) return null;
  return (
    <a
      href={url}
      target="_blank"
      rel="noopener noreferrer"
      className={`inline-flex items-baseline gap-1 text-cloth-soft underline decoration-rule underline-offset-4
        hover:decoration-cloth-soft ${className}`}
    >
      {children}
      <ArrowUpRight size={14} className="shrink-0 self-center" aria-hidden />
      <span className="sr-only">(Légifrance, nouvel onglet)</span>
    </a>
  );
}

export function ErrorMessage({ children }: { children: ReactNode }) {
  return (
    <p role="alert" className="flex items-start gap-2 rounded-md bg-label-pale px-4 py-3 text-label">
      <TriangleAlert size={20} className="mt-0.5 shrink-0" aria-hidden />
      <span>{children}</span>
    </p>
  );
}

/** L'attente, avec les secondes écoulées. Elles ne sont pas lues à voix haute. */
export function Waiting({ children, onStop }: { children: ReactNode; onStop?: () => void }) {
  const [seconds, setSeconds] = useState(0);
  useEffect(() => {
    const started = performance.now();
    const timer = setInterval(() => setSeconds(Math.round((performance.now() - started) / 1000)), 1000);
    return () => clearInterval(timer);
  }, []);
  return (
    <div className="flex flex-wrap items-center gap-x-4 gap-y-2 rounded-md border border-rule bg-white px-4 py-3">
      <LoaderCircle size={20} className="animate-spin text-cloth-soft motion-reduce:animate-none" aria-hidden />
      <p role="status" className="flex-1">{children}</p>
      <span className="text-soft tabular-nums" aria-hidden>{seconds} s</span>
      {onStop && <Button onClick={onStop}><Square size={16} aria-hidden /> Arrêter</Button>}
    </div>
  );
}

export function PageTitle({ title, children }: { title: string; children: ReactNode }) {
  return (
    <header className="mb-6">
      <h1 className="text-3xl leading-tight sm:text-4xl">{title}</h1>
      <p className="mt-2 max-w-[70ch] text-soft">{children}</p>
    </header>
  );
}

import { Minus, Plus } from "lucide-react";

interface StepperProps {
  value: number;
  min?: number;
  max: number;
  onChange: (nextValue: number) => void;
}

export function Stepper({ value, min = 1, max, onChange }: StepperProps) {
  return (
    <div className="inline-flex items-center rounded-xl border border-slate-200 bg-slate-50 p-1 dark:border-slate-700 dark:bg-slate-800">
      <button
        type="button"
        aria-label="Decrease tickets"
        disabled={value <= min}
        onClick={() => onChange(Math.max(min, value - 1))}
        className="rounded-lg p-2 text-slate-700 transition hover:bg-white disabled:opacity-40 dark:text-slate-200 dark:hover:bg-slate-700"
      >
        <Minus className="h-4 w-4" />
      </button>
      <span
        data-testid="stepper-value"
        className="min-w-[3rem] text-center text-base font-semibold text-slate-900 dark:text-white"
      >
        {value}
      </span>
      <button
        type="button"
        aria-label="Increase tickets"
        disabled={value >= max}
        onClick={() => onChange(Math.min(max, value + 1))}
        className="rounded-lg p-2 text-slate-700 transition hover:bg-white disabled:opacity-40 dark:text-slate-200 dark:hover:bg-slate-700"
      >
        <Plus className="h-4 w-4" />
      </button>
    </div>
  );
}

import type { ReactNode } from "react";

export default function Card({ title, children, className = "" }: { title?: string; children: ReactNode; className?: string }) {
  return (
    <div className={`bg-white rounded-lg shadow-sm border border-gray-200 p-4 ${className}`}>
      {title && <h3 className="text-sm font-semibold text-gray-600 mb-3 uppercase tracking-wide">{title}</h3>}
      {children}
    </div>
  );
}

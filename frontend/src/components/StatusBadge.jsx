import { statusClass } from "../utils/badges";

export const StatusBadge = ({ status }) => (
  <span
    className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${statusClass(status)}`}
  >
    {status ?? "—"}
  </span>
);

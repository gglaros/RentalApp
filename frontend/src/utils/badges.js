const STATUS_CLASSES = {
  APPROVED: "bg-emerald-500/15 text-emerald-400 border border-emerald-500/30",
  PENDING: "bg-yellow-500/15 text-yellow-400 border border-yellow-500/30",
  REJECTED: "bg-red-500/15 text-red-400 border border-red-500/30",
};

const ROLE_CLASSES = {
  ADMIN: "bg-purple-500/15 text-purple-400 border border-purple-500/30",
  OWNER: "bg-blue-500/15 text-blue-400 border border-blue-500/30",
  TENANT: "bg-emerald-500/15 text-emerald-400 border border-emerald-500/30",
};

const NEUTRAL = "bg-slate-500/15 text-slate-300 border border-slate-500/30";

export const statusClass = (status) => STATUS_CLASSES[status?.toUpperCase()] ?? NEUTRAL;

export const roleClass = (role) => ROLE_CLASSES[role?.toUpperCase()] ?? NEUTRAL;

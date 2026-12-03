import { useContext, useState } from "react";
import { useNavigate } from "react-router-dom";
import UserContext from "../context/UserContext";
import { useDemoMode } from "../hooks/useDemoMode";
import { notifyError } from "../utils/notify";

const ROLES = [
  { role: "OWNER", label: "Owner", hint: "List properties, review tenant requests" },
  { role: "TENANT", label: "Tenant", hint: "Browse and apply for homes" },
  { role: "ADMIN", label: "Admin", hint: "Approve listings and photos" },
];

export const DemoLogin = () => {
  const demoMode = useDemoMode();
  const { demoLogin } = useContext(UserContext);
  const navigate = useNavigate();
  const [busy, setBusy] = useState(null);

  if (!demoMode) return null;

  const enter = async (role) => {
    setBusy(role);
    try {
      await demoLogin(role);
      navigate("/profile", { replace: true });
    } catch (err) {
      notifyError(err, "Demo login failed");
    } finally {
      setBusy(null);
    }
  };

  return (
    <div className="mt-8 border-t border-slate-800 pt-6">
      <p className="text-center text-sm font-semibold text-slate-200">Try the demo — no sign-up needed</p>
      <div className="mt-4 grid gap-2">
        {ROLES.map(({ role, label, hint }) => (
          <button
            key={role}
            type="button"
            disabled={busy !== null}
            onClick={() => enter(role)}
            className="flex items-center justify-between rounded-xl border border-violet-500/30 bg-violet-500/10 px-4 py-3 text-left transition hover:bg-violet-500/20 disabled:opacity-50"
          >
            <span>
              <span className="block text-sm font-semibold text-violet-200">Log in as {label}</span>
              <span className="block text-xs text-slate-400">{hint}</span>
            </span>
            <span className="text-violet-300">{busy === role ? "…" : "→"}</span>
          </button>
        ))}
      </div>
    </div>
  );
};

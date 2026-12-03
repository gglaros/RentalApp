import { Link, useNavigate } from "react-router-dom";

export const StatusPage = ({ code, title, text, tone = "violet" }) => {
  const navigate = useNavigate();
  const accent = tone === "red" ? "text-red-400" : "text-violet-400";

  return (
    <div className="min-h-[70vh] bg-slate-950 text-white flex items-center justify-center px-4">
      <div className="w-full max-w-md rounded-3xl border border-slate-800 bg-slate-900/80 p-10 text-center shadow-2xl">
        <p className={`text-6xl font-extrabold tracking-tight ${accent}`}>{code}</p>
        <h1 className="mt-4 text-2xl font-bold">{title}</h1>
        <p className="mt-2 text-slate-400">{text}</p>
        <div className="mt-8 flex justify-center gap-3">
          <button
            type="button"
            onClick={() => navigate(-1)}
            className="rounded-xl border border-slate-700 px-5 py-2.5 text-sm font-semibold text-slate-200 hover:bg-slate-800"
          >
            Go back
          </button>
          <Link
            to="/"
            className="rounded-xl bg-violet-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-violet-500"
          >
            Home
          </Link>
        </div>
      </div>
    </div>
  );
};

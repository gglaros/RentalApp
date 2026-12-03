import { useState, useContext, useEffect } from "react";
import { useNavigate, Link } from "react-router-dom";
import UserContext from "../context/UserContext";
import { usersApi } from "../api/users";
import { errorMessage } from "../utils/api";
import { notifySuccess } from "../utils/notify";
import { firstError, validateUser } from "../utils/validation";

export const Edit = () => {
  const { userProfile, fetchProfile } = useContext(UserContext);

  const [email, setEmail] = useState("");
  const [name, setName] = useState("");
  const [lastName, setLastName] = useState("");
  const [role, setRole] = useState("OWNER");
  const [password, setPassword] = useState("");
  const [phone, setPhone] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const navigate = useNavigate();

  const [saved, setSaved] = useState(false);

  useEffect(() => {
    fetchProfile();
  }, [fetchProfile]);

  useEffect(() => {
    if (!saved) return;
    const timer = setTimeout(() => navigate("/profile"), 800);
    return () => clearTimeout(timer);
  }, [saved, navigate]);

  useEffect(() => {
    if (userProfile) {
      setEmail(userProfile.email || "");
      setName(userProfile.first_name || "");
      setLastName(userProfile.last_name || "");
      setPhone(userProfile.phone || "");
      setRole(userProfile.role || "OWNER");
    }
  }, [userProfile]);

  const onSubmit = async (e) => {
    e.preventDefault();
    const problem = firstError(
      validateUser({ email, password, firstName: name, lastName, phone }, { passwordRequired: false })
    );
    if (problem) {
      setError(problem);
      return;
    }
    setLoading(true);
    setError("");

    try {
      await usersApi.update(userProfile.id, {
        first_name: name,
        last_name: lastName,
        phone,
        password,
        email,
      });

      notifySuccess("Profile updated successfully");
      fetchProfile();
      setSaved(true);
    } catch (err) {
      setError(errorMessage(err, "Failed to update profile"));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white px-4 py-10 flex items-center justify-center">
      <div className="w-full max-w-xl">
        <div className="rounded-3xl border border-slate-800 bg-slate-900/80 shadow-2xl backdrop-blur p-8 md:p-10">
          <div className="mb-8 text-center">
            <h1 className="text-4xl font-bold tracking-tight">Edit Profile</h1>
            <p className="mt-2 text-slate-400">
              Update your personal information
            </p>
          </div>


          {error && (
            <div className="mb-4 rounded-xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-400">
              {error}
            </div>
          )}

          <form onSubmit={onSubmit} className="space-y-5">
            <div className="grid gap-5 md:grid-cols-2">
              <div className="flex flex-col text-left">
                <label className="mb-2 text-sm font-medium text-slate-300">
                  First Name
                </label>
                <input
                  type="text"
                  className="rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-white placeholder:text-slate-500 outline-none transition focus:border-purple-500 focus:ring-2 focus:ring-purple-500/20"
                  placeholder="First name"
                  value={name}
                  required
                  onChange={(e) => setName(e.target.value)}
                />
              </div>

              <div className="flex flex-col text-left">
                <label className="mb-2 text-sm font-medium text-slate-300">
                  Last Name
                </label>
                <input
                  type="text"
                  className="rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-white placeholder:text-slate-500 outline-none transition focus:border-purple-500 focus:ring-2 focus:ring-purple-500/20"
                  placeholder="Last name"
                  value={lastName}
                  required
                  onChange={(e) => setLastName(e.target.value)}
                />
              </div>
            </div>

            <div className="flex flex-col text-left">
              <label className="mb-2 text-sm font-medium text-slate-300">
                Email
              </label>
              <input
                type="email"
                className="rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-white placeholder:text-slate-500 outline-none transition focus:border-purple-500 focus:ring-2 focus:ring-purple-500/20"
                placeholder="name@example.com"
                value={email}
                required
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>

            <div className="grid gap-5 md:grid-cols-2">
              <div className="flex flex-col text-left">
                <label className="mb-2 text-sm font-medium text-slate-300">
                  Phone
                </label>
                <input
                  type="text"
                  className="rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-white placeholder:text-slate-500 outline-none transition focus:border-purple-500 focus:ring-2 focus:ring-purple-500/20"
                  placeholder="Phone number"
                  value={phone}
                  required
                  maxLength={10}
                  onChange={(e) => setPhone(e.target.value)}
                />
              </div>

              <div className="flex flex-col text-left">
                <label className="mb-2 text-sm font-medium text-slate-300">
                  Role
                </label>
                <input
                  type="text"
                  value={role}
                  disabled
                  className="rounded-xl border border-slate-800 bg-slate-800 px-4 py-3 text-slate-400 cursor-not-allowed"
                />
              </div>
            </div>

            <div className="flex flex-col text-left">
              <label className="mb-2 text-sm font-medium text-slate-300">
                New Password
              </label>
              <input
                type="password"
                className="rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-white placeholder:text-slate-500 outline-none transition focus:border-purple-500 focus:ring-2 focus:ring-purple-500/20"
                placeholder="Leave empty if you don't want to change it"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </div>

            <div className="flex gap-3 pt-2">
              <button
                type="submit"
                disabled={loading}
                className={`flex-1 rounded-xl px-4 py-3 font-semibold transition ${
                  loading
                    ? "bg-slate-700 text-slate-400 cursor-not-allowed"
                    : "bg-purple-500 text-white hover:bg-purple-400 active:scale-[0.98]"
                }`}
              >
                {loading ? "Saving..." : "Confirm"}
              </button>

              <button
                type="button"
                onClick={() => navigate("/profile")}
                className="flex-1 rounded-xl border border-slate-700 bg-slate-800 px-4 py-3 font-semibold text-slate-200 transition hover:bg-slate-700"
              >
                Cancel
              </button>
            </div>

            <p className="text-center text-sm text-slate-400 pt-2">
              Want a new account instead?{" "}
              <Link to="/signup" className="text-purple-400 hover:underline">
                Sign Up
              </Link>
            </p>
          </form>
        </div>
      </div>
    </div>
  );
};
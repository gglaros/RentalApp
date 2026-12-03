import { useContext, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import UserContext from "../../context/UserContext";
import TenantContext from "../../context/TenantContext";
import { statusClass } from "../../utils/badges";

export const TenantApps = () => {
  const { userProfile,fetchProfile } = useContext(UserContext);
  const { cancelApp } = useContext(TenantContext);
  const navigate = useNavigate();


  useEffect(() => {
    fetchProfile();
  }, [fetchProfile]);

  const handleCancel = async (app) => {
    if (!window.confirm(`Cancel your application for ${app.property.address}?`)) return;
    await cancelApp(app.id);
    fetchProfile();
  };


  return (
    <div className="min-h-screen bg-slate-950 text-white px-4 py-10">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8 text-center">
          <h1 className="text-4xl font-bold tracking-tight">My Applications</h1>
          <p className="mt-2 text-slate-400">
            Track and manage your tenant applications
          </p>
        </div>


        <div className="overflow-hidden rounded-3xl border border-slate-800 bg-slate-900/80 shadow-2xl backdrop-blur">
          {userProfile?.tenant_applications?.length > 0 ? (
            <div className="overflow-x-auto">
              <table className="w-full text-sm md:text-base">
                <thead className="bg-slate-800/80 text-slate-300">
                  <tr>
                    <th className="px-6 py-4  font-semibold">Address</th>
                    <th className="px-6 py-4  font-semibold">Unit</th>
                    <th className="px-6 py-4  font-semibold">Description</th>
                    <th className="px-6 py-4  font-semibold">Status</th>
                    <th className="px-6 py-4  font-semibold">Owner Email</th>
                    <th className="px-6 py-4 text-center font-semibold">Action</th>
                  
                  
                  </tr>
                </thead>

                <tbody>
                  {userProfile.tenant_applications.map((app, index) => (
                    <tr
                      key={app.id || index}
                      className="border-t border-slate-800 hover:bg-slate-800/40 transition-colors"
                    >
                      <td
                        className="px-6 py-4 font-medium text-slate-100 cursor-pointer hover:text-violet-300"
                        onClick={() => app.property.id && navigate(`/property/${app.property.id}`)}
                      >
                        {app.property.address}
                      </td>

                      <td className="px-6 py-4 text-slate-300">
                        {app.property.unit_number}
                      </td>

                      <td className="px-6 py-4 text-slate-300 max-w-xs truncate">
                        {app.property.description}
                      </td>

                      <td className="px-6 py-4">
                        <span
                          className={`inline-flex rounded-full px-3 py-1 text-xs md:text-sm font-semibold ${statusClass(
                            app.status
                          )}`}
                        >
                          {app.status}
                        </span>
                      </td>

                      <td className="px-6 py-4 text-slate-300 break-all">
                        {app.property.owner?.email}
                      </td>

                      <td className="px-6 py-4 text-center">
                        <button
                          type="button"
                          onClick={() => handleCancel(app)}
                          className="rounded-xl border border-red-500/30 bg-red-500/10 px-4 py-2 text-sm font-medium text-red-400 transition-all hover:bg-red-500/20"
                        >
                          {app.status === "PENDING" ? "Cancel" : "Remove"}
                        </button>
                      </td>


                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center px-6 py-16 text-center">
              <h2 className="text-2xl font-semibold text-slate-200">
                No applications yet
              </h2>
              <p className="mt-2 text-slate-400">
                Your tenant applications will appear here.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
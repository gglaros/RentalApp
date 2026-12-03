import { createContext, useCallback, useMemo, useState } from "react";
import { adminApi } from "../api/admin";
import { notifyError, notifySuccess } from "../utils/notify";

const AdminContext = createContext();

function AdminProvider({ children }) {
  const [apps, setApps] = useState([]);
  const [users, setUsers] = useState([]);

  const getAllApps = useCallback(async () => {
    try {
      setApps(await adminApi.listOwnerApps());
    } catch (error) {
      notifyError(error, "Failed to load owner applications.");
    }
  }, []);

  const getAllUsers = useCallback(async () => {
    try {
      setUsers(await adminApi.listUsers());
    } catch (error) {
      notifyError(error, "Failed to load users.");
    }
  }, []);

  const changeAppStatus = useCallback(async (appId, status) => {
    try {
      await adminApi.changeOwnerAppStatus(appId, status);
      notifySuccess(status === "APPROVED" ? "Property approved and published." : `Application ${status.toLowerCase()}.`);
    } catch (error) {
      notifyError(error, "Failed to change application status.");
    }
  }, []);

  const deleteUser = useCallback(async (userId) => {
    try {
      await adminApi.deleteUser(userId);
      notifySuccess("User deleted.");
    } catch (error) {
      notifyError(error, "Failed to delete user.");
    }
  }, []);

  const valueToShare = useMemo(
    () => ({ getAllApps, getAllUsers, changeAppStatus, deleteUser, apps, users }),
    [getAllApps, getAllUsers, changeAppStatus, deleteUser, apps, users]
  );

  return <AdminContext.Provider value={valueToShare}>{children}</AdminContext.Provider>;
}

export { AdminProvider };
export default AdminContext;

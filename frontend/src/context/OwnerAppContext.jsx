import { createContext, useCallback, useContext, useMemo } from "react";
import UserContext from "../context/UserContext";
import { ownerAppsApi, tenantAppsApi } from "../api/applications";
import { notifyError, notifySuccess } from "../utils/notify";

const OwnerAppContext = createContext();

const STATUS_MESSAGES = {
  APPROVED: "Request approved.",
  REJECTED: "Request rejected.",
};

function OwnerAppProvider({ children }) {
  const { fetchProfile } = useContext(UserContext);

  const makeApp = useCallback(async (propertyId) => {
    try {
      await ownerAppsApi.create(propertyId);
      notifySuccess("Application sent to the admin.");
      return true;
    } catch (error) {
      notifyError(error, "Failed to send application.");
      return false;
    } finally {
      fetchProfile();
    }
  }, [fetchProfile]);

  const deleteApp = useCallback(async (appId) => {
    try {
      await ownerAppsApi.remove(appId);
      notifySuccess("Application deleted.");
    } catch (error) {
      notifyError(error, "Failed to delete application.");
    } finally {
      fetchProfile();
    }
  }, [fetchProfile]);

  const changeRequestStatus = useCallback(async (appId, status) => {
    try {
      const data = await tenantAppsApi.changeStatus(appId, status);
      notifySuccess(STATUS_MESSAGES[status] ?? "Request updated.");
      return data;
    } catch (error) {
      notifyError(error, "Failed to change request status.");
      return null;
    } finally {
      await fetchProfile();
    }
  }, [fetchProfile]);

  const deleteRequest = useCallback(async (appId) => {
    try {
      await tenantAppsApi.removeForOwner(appId);
      notifySuccess("Request deleted.");
    } catch (error) {
      notifyError(error, "Failed to delete request.");
    } finally {
      fetchProfile();
    }
  }, [fetchProfile]);

  const valueToShare = useMemo(
    () => ({ makeApp, deleteApp, changeRequestStatus, deleteRequest }),
    [makeApp, deleteApp, changeRequestStatus, deleteRequest]
  );

  return <OwnerAppContext.Provider value={valueToShare}>{children}</OwnerAppContext.Provider>;
}

export { OwnerAppProvider };
export default OwnerAppContext;

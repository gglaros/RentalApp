import { createContext, useCallback, useMemo } from "react";
import { tenantAppsApi } from "../api/applications";
import { notifyError, notifySuccess } from "../utils/notify";

const TenantContext = createContext();

function TenantProvider({ children }) {
  const makeApp = useCallback(async (propertyId) => {
    try {
      await tenantAppsApi.apply(propertyId);
      notifySuccess("Application sent to the owner.");
      return true;
    } catch (error) {
      notifyError(error, "Failed to send application.");
      return false;
    }
  }, []);

  const cancelApp = useCallback(async (appId) => {
    try {
      await tenantAppsApi.cancel(appId);
      notifySuccess("Application cancelled.");
      return true;
    } catch (error) {
      notifyError(error, "Failed to cancel application.");
      return false;
    }
  }, []);

  const valueToShare = useMemo(() => ({ makeApp, cancelApp }), [makeApp, cancelApp]);

  return <TenantContext.Provider value={valueToShare}>{children}</TenantContext.Provider>;
}

export { TenantProvider };
export default TenantContext;

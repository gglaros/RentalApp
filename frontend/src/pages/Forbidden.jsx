import { StatusPage } from "../components/StatusPage";

export const Forbidden = () => (
  <StatusPage
    code="403"
    tone="red"
    title="Access denied"
    text="Your account doesn't have permission to view this page."
  />
);

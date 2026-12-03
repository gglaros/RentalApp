import { DemoBanner } from "./DemoBanner";
import { Navbar } from "./Navbar";

export const Layout = ({ children }) => (
  <div className="bg-background text-foreground">
    <Navbar />
    <main className="pt-20 pb-8">{children}</main>
    <DemoBanner />
  </div>
);

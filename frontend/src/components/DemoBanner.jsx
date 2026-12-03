import { useDemoMode } from "../hooks/useDemoMode";

export const DemoBanner = () => {
  const demoMode = useDemoMode();
  if (!demoMode) return null;

  return (
    <div className="fixed inset-x-0 bottom-0 z-40 bg-violet-600/90 px-4 py-1.5 text-center text-xs font-medium text-white backdrop-blur">
      Demo version — anyone can log in and data is reset every night. Please don't enter real personal information.
    </div>
  );
};

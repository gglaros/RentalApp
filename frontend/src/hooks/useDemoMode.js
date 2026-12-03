import { useEffect, useState } from "react";
import { usersApi } from "../api/users";

let cached = null;

const loadDemoMode = () => {
  if (!cached) {
    cached = usersApi
      .meta()
      .then((meta) => Boolean(meta.demo_mode))
      .catch(() => {
        cached = null;
        return false;
      });
  }
  return cached;
};

export function useDemoMode() {
  const [demoMode, setDemoMode] = useState(false);

  useEffect(() => {
    let active = true;
    loadDemoMode().then((value) => active && setDemoMode(value));
    return () => {
      active = false;
    };
  }, []);

  return demoMode;
}

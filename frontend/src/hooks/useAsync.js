import { useCallback, useEffect, useRef, useState } from "react";

export function useAsync(asyncFn, { immediate = true } = {}) {
  const [state, setState] = useState({ data: null, loading: immediate, error: null });
  const latestCall = useRef(0);

  const run = useCallback(async () => {
    const callId = ++latestCall.current;
    setState((prev) => ({ ...prev, loading: true, error: null }));
    try {
      const data = await asyncFn();
      if (callId === latestCall.current) setState({ data, loading: false, error: null });
      return data;
    } catch (error) {
      if (callId === latestCall.current) setState((prev) => ({ ...prev, loading: false, error }));
      return undefined;
    }
  }, [asyncFn]);

  useEffect(() => {
    const calls = latestCall;
    if (immediate) run();
    return () => {
      calls.current++;
    };
  }, [run, immediate]);

  const setData = useCallback(
    (update) =>
      setState((prev) => ({ ...prev, data: typeof update === "function" ? update(prev.data) : update })),
    []
  );

  return { ...state, reload: run, setData };
}

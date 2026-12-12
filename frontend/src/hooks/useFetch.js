import { useCallback, useEffect, useState } from "react";

export default function useFetch(fn, deps = []) {
  const [result, setResult] = useState({ key: null, data: null, error: null });
  const [tick, setTick] = useState(0);
  const reload = useCallback(() => setTick((t) => t + 1), []);

  // identifies "this exact request": same inputs + same reload count
  const key = `${JSON.stringify(deps)}#${tick}`;

  useEffect(() => {
    let ignore = false; // ignore answers that arrive after the inputs changed
    fn()
      .then((data) => {
        if (!ignore) setResult({ key, data, error: null });
      })
      .catch((error) => {
        if (!ignore) setResult((prev) => ({ key, data: prev.data, error }));
      });
    return () => {
      ignore = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);

  const loading = result.key !== key; // derived, no setState in the effect
  return {
    data: result.data,
    error: result.key === key ? result.error : null,
    loading,
    reload,
  };
}

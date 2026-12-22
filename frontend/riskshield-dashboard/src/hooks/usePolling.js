import { useCallback, useEffect, useRef, useState } from "react";

/**
 * Runs an async fetcher on mount and every `intervalMs`, exposing the latest
 * data, loading/error state and a manual refresh.
 */
export function usePolling(fetcher, intervalMs = 30000) {

    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [updatedAt, setUpdatedAt] = useState(null);

    const fetcherRef = useRef(fetcher);

    useEffect(() => {
        fetcherRef.current = fetcher;
    }, [fetcher]);

    const load = useCallback(async (silent = false) => {

        if (!silent) {
            setLoading(true);
        }

        try {

            const result = await fetcherRef.current();

            setData(result);
            setError(null);
            setUpdatedAt(new Date());

        } catch (err) {

            console.error("RiskShield API error:", err);

            setError(
                "Unable to reach the RiskShield API. Make sure FastAPI is running on port 8000."
            );

        } finally {

            if (!silent) {
                setLoading(false);
            }

        }

    }, []);

    useEffect(() => {

        load();

        const timer = setInterval(() => {

            if (!document.hidden) {
                load(true);
            }

        }, intervalMs);

        return () => clearInterval(timer);

    }, [load, intervalMs]);

    return {
        data,
        loading,
        error,
        updatedAt,
        refresh: () => load(),
    };

}

export default usePolling;

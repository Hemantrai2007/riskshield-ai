import { useEffect, useMemo, useRef, useState } from "react";

import {
    ArrowLeftRight,
    ChevronLeft,
    ChevronRight,
    Search,
    ShieldAlert,
} from "lucide-react";

import PageHeader from "../components/PageHeader";
import TransactionTable from "../components/TransactionTable";

import {
    getMeta,
    getTransactions,
} from "../services/api";

import usePolling from "../hooks/usePolling";

const SORT_OPTIONS = [
    { value: "risk_score", label: "Risk score" },
    { value: "amount", label: "Amount" },
    { value: "timestamp", label: "Date" },
    { value: "transaction_id", label: "Transaction ID" },
];

const PAGE_SIZES = [10, 25, 50, 100];

const ALL = "ALL";

const Transactions = ({ onConnectionChange = () => {} }) => {

    const [meta, setMeta] = useState({});
    const [searchInput, setSearchInput] = useState("");
    const [search, setSearch] = useState("");
    const [riskLevel, setRiskLevel] = useState(ALL);
    const [recommendation, setRecommendation] = useState(ALL);
    const [sort, setSort] = useState("risk_score");
    const [order, setOrder] = useState("desc");
    const [limit, setLimit] = useState(25);
    const [offset, setOffset] = useState(0);

    useEffect(() => {

        getMeta()
            .then(setMeta)
            .catch((err) => console.error("Unable to load filter options:", err));

    }, []);

    // Debounce free-text search so we don't hit the API on every keystroke.
    useEffect(() => {

        const timer = setTimeout(() => {
            setSearch(searchInput.trim());
            setOffset(0);
        }, 300);

        return () => clearTimeout(timer);

    }, [searchInput]);

    const params = useMemo(() => {

        const next = {
            limit,
            offset,
            sort,
            order,
        };

        if (riskLevel !== ALL) {
            next.risk_level = riskLevel;
        }

        if (recommendation !== ALL) {
            next.recommendation = recommendation;
        }

        if (search) {
            next.search = search;
        }

        return next;

    }, [limit, offset, sort, order, riskLevel, recommendation, search]);

    const queryKey = JSON.stringify(params);

    const {
        data,
        loading,
        error,
        updatedAt,
        refresh,
    } = usePolling(
        () => getTransactions(params),
        30000
    );

    useEffect(() => {
        onConnectionChange(!error);
    }, [error, onConnectionChange]);

    // Refetch whenever the query parameters change (skip the hook's own mount load).
    const mounted = useRef(false);

    useEffect(() => {

        if (!mounted.current) {
            mounted.current = true;
            return;
        }

        refresh();
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [queryKey]);

    const transactions = data?.transactions || [];
    const total = Number(data?.total || 0);

    const pageIndex = Math.floor(offset / limit) + 1;
    const pageCount = Math.max(1, Math.ceil(total / limit));

    const resetPage = (setter) => (event) => {
        setter(event.target.value);
        setOffset(0);
    };

    const goToPage = (nextOffset) => {
        setOffset(Math.max(0, nextOffset));
    };

    return (

        <>

            <PageHeader
                icon={<ArrowLeftRight size={22} />}
                title="Transactions"
                subtitle="Search, filter and page through scored transactions"
                loading={loading}
                updatedAt={updatedAt}
                onRefresh={refresh}
            />


            {error && (
                <div className="error-box">
                    <ShieldAlert size={20} />
                    <span>{error}</span>
                </div>
            )}


            <section className="panel transactions-panel">

                <div className="panel-header">

                    <div>
                        <h3>All Transactions</h3>
                        <p>
                            {total.toLocaleString("en-IN")} matching transactions
                            {search ? ` for “${search}”` : ""}
                        </p>
                    </div>

                    <div className="transaction-count neutral">
                        {total.toLocaleString("en-IN")} <span>total</span>
                    </div>

                </div>


                <div className="table-controls">

                    <div className="search-box">

                        <Search size={14} />

                        <input
                            type="search"
                            placeholder="Search ID, device, channel, country..."
                            value={searchInput}
                            onChange={(event) => setSearchInput(event.target.value)}
                        />

                    </div>

                    <div className="filters-row">

                        <div className="filter-box">

                            <select
                                aria-label="Risk level"
                                value={riskLevel}
                                onChange={resetPage(setRiskLevel)}
                            >

                                <option value={ALL}>All risk levels</option>

                                {(meta.risk_levels || ["LOW", "MEDIUM", "HIGH"]).map(
                                    (level) => (
                                        <option key={level} value={level}>
                                            {level} risk
                                        </option>
                                    )
                                )}

                            </select>

                        </div>

                        <div className="filter-box">

                            <select
                                aria-label="Recommendation"
                                value={recommendation}
                                onChange={resetPage(setRecommendation)}
                            >

                                <option value={ALL}>All recommendations</option>

                                {(meta.recommendations || []).map((item) => (
                                    <option key={item} value={item}>
                                        {item.replace("_", " ")}
                                    </option>
                                ))}

                            </select>

                        </div>

                        <div className="filter-box">

                            <select
                                aria-label="Sort by"
                                value={sort}
                                onChange={resetPage(setSort)}
                            >

                                {SORT_OPTIONS.map((option) => (
                                    <option key={option.value} value={option.value}>
                                        Sort: {option.label}
                                    </option>
                                ))}

                            </select>

                        </div>

                        <div className="filter-box">

                            <select
                                aria-label="Sort order"
                                value={order}
                                onChange={resetPage(setOrder)}
                            >

                                <option value="desc">Descending</option>
                                <option value="asc">Ascending</option>

                            </select>

                        </div>

                    </div>

                </div>


                {loading && !data ? (
                    <div className="loading">Loading transactions...</div>
                ) : (
                    <TransactionTable transactions={transactions} />
                )}


                <div className="pagination">

                    <span className="pagination-info">
                        Page {pageIndex} of {pageCount}
                        {total > 0 && (
                            <>
                                {" "}· showing{" "}
                                {Math.min(offset + 1, total)}–
                                {Math.min(offset + limit, total)} of{" "}
                                {total.toLocaleString("en-IN")}
                            </>
                        )}
                    </span>

                    <div className="pagination-controls">

                        <label className="page-size">

                            Rows

                            <select
                                value={limit}
                                onChange={(event) => {
                                    setLimit(Number(event.target.value));
                                    setOffset(0);
                                }}
                            >

                                {PAGE_SIZES.map((size) => (
                                    <option key={size} value={size}>
                                        {size}
                                    </option>
                                ))}

                            </select>

                        </label>

                        <button
                            type="button"
                            className="page-btn"
                            onClick={() => goToPage(offset - limit)}
                            disabled={offset <= 0 || loading}
                        >
                            <ChevronLeft size={15} />
                            Prev
                        </button>

                        <button
                            type="button"
                            className="page-btn"
                            onClick={() => goToPage(offset + limit)}
                            disabled={offset + limit >= total || loading}
                        >
                            Next
                            <ChevronRight size={15} />
                        </button>

                    </div>

                </div>

            </section>

        </>

    );

};

export default Transactions;

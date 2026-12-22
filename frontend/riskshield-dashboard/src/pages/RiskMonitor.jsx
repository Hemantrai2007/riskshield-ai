import { useEffect, useState } from "react";

import {
    ShieldAlert,
    Siren,
} from "lucide-react";

import PageHeader from "../components/PageHeader";
import StatCard from "../components/StatCard";
import TransactionTable from "../components/TransactionTable";

import {
    getHighRiskTransactions,
    getSummary,
} from "../services/api";

import usePolling from "../hooks/usePolling";

const LIMITS = [10, 25, 50, 100];

const RiskMonitor = ({ onConnectionChange = () => {} }) => {

    const [limit, setLimit] = useState(25);

    const {
        data,
        loading,
        error,
        updatedAt,
        refresh,
    } = usePolling(
        async () => {

            const [highRisk, summary] = await Promise.all([
                getHighRiskTransactions(limit),
                getSummary(),
            ]);

            return { highRisk, summary };

        },
        15000
    );

    useEffect(() => {
        onConnectionChange(!error);
    }, [error, onConnectionChange]);

    const transactions = Array.isArray(data?.highRisk)
        ? data.highRisk
        : data?.highRisk?.transactions || [];

    const summary = data?.summary;
    const distribution = summary?.risk_distribution || {};

    const highCount = Number(distribution.HIGH || 0);
    const total = Number(summary?.total_transactions || 0);

    const highShare =
        total > 0
            ? ((highCount / total) * 100).toFixed(1)
            : "0.0";

    return (

        <>

            <PageHeader
                icon={<ShieldAlert size={22} />}
                title="Risk Monitor"
                subtitle="Review queue of high-risk transactions, refreshed every 15 seconds"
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


            <section className="stats-grid">

                <StatCard
                    title="High-Risk Transactions"
                    value={highCount.toLocaleString("en-IN")}
                    description="Flagged for manual review"
                    icon={<Siren />}
                    type="red"
                />

                <StatCard
                    title="Share of Portfolio"
                    value={`${highShare}%`}
                    description="High-risk transactions vs total"
                    icon={<ShieldAlert />}
                    type="yellow"
                />

                <StatCard
                    title="Transactions Reviewed (Page)"
                    value={transactions.length.toLocaleString("en-IN")}
                    description={`Top ${limit} by risk score`}
                    icon={<ShieldAlert />}
                    type="blue"
                />

                <StatCard
                    title="Total Transactions"
                    value={total.toLocaleString("en-IN")}
                    description="Across the scored dataset"
                    icon={<ShieldAlert />}
                    type="green"
                />

            </section>


            <section className="panel transactions-panel">

                <div className="panel-header">

                    <div>
                        <h3>High-Risk Review Queue</h3>
                        <p>Highest risk scores first</p>
                    </div>

                    <div className="filters-row">

                        <div className="filter-box">

                            <select
                                aria-label="Queue size"
                                value={limit}
                                onChange={(event) => setLimit(Number(event.target.value))}
                            >

                                {LIMITS.map((size) => (
                                    <option key={size} value={size}>
                                        Top {size}
                                    </option>
                                ))}

                            </select>

                        </div>

                        <div className="transaction-count">
                            {transactions.length}
                            <span>shown</span>
                        </div>

                    </div>

                </div>


                {loading && !data ? (
                    <div className="loading">Loading review queue...</div>
                ) : (
                    <TransactionTable transactions={transactions} />
                )}

            </section>

        </>

    );

};

export default RiskMonitor;

import { useMemo, useState } from "react";
import {
    Search,
    Filter,
} from "lucide-react";

const TransactionTable = ({
    transactions = [],
}) => {

    const [search, setSearch] =
        useState("");

    const [filter, setFilter] =
        useState("ALL");


    const filteredTransactions =
        useMemo(() => {

            return transactions.filter(
                (transaction) => {

                    const text =
                        `${transaction.transaction_id || ""}
                        ${transaction.amount || ""}
                        ${transaction.risk_level || ""}
                        ${transaction.recommendation || ""}`
                            .toLowerCase();

                    const matchesSearch =
                        text.includes(
                            search.toLowerCase()
                        );

                    const matchesFilter =
                        filter === "ALL" ||
                        transaction.risk_level === filter;

                    return (
                        matchesSearch &&
                        matchesFilter
                    );
                }
            );

        }, [transactions, search, filter]);


    return (
        <div>

            <div className="table-controls">

                <div className="search-box">

                    <Search size={17} />

                    <input
                        type="text"
                        placeholder="Search transactions..."
                        value={search}
                        onChange={(e) =>
                            setSearch(e.target.value)
                        }
                    />

                </div>


                <div className="filter-box">

                    <Filter size={17} />

                    <select
                        value={filter}
                        onChange={(e) =>
                            setFilter(e.target.value)
                        }
                    >

                        <option value="ALL">
                            All Risk Levels
                        </option>

                        <option value="HIGH">
                            High Risk
                        </option>

                        <option value="MEDIUM">
                            Medium Risk
                        </option>

                        <option value="LOW">
                            Low Risk
                        </option>

                    </select>

                </div>

            </div>


            {filteredTransactions.length === 0 ? (

                <div className="empty-state">

                    No matching transactions found.

                </div>

            ) : (

                <div className="table-wrapper">

                    <table>

                        <thead>

                            <tr>

                                <th>
                                    Transaction
                                </th>

                                <th>
                                    Amount
                                </th>

                                <th>
                                    Risk Score
                                </th>

                                <th>
                                    Risk Level
                                </th>

                                <th>
                                    Recommendation
                                </th>

                                <th>
                                    Risk Reason
                                </th>

                            </tr>

                        </thead>


                        <tbody>

                            {filteredTransactions.map(
                                (transaction, index) => (

                                    <tr
                                        key={
                                            transaction.transaction_id ||
                                            index
                                        }
                                    >

                                        <td>

                                            <strong>
                                                #
                                                {
                                                    transaction.transaction_id
                                                }
                                            </strong>

                                        </td>


                                        <td>

                                            ₹
                                            {Number(
                                                transaction.amount || 0
                                            ).toLocaleString(
                                                "en-IN",
                                                {
                                                    minimumFractionDigits: 2,
                                                }
                                            )}

                                        </td>


                                        <td>

                                            <div className="score">

                                                <strong>
                                                    {Number(
                                                        transaction.risk_score || 0
                                                    ).toFixed(1)}
                                                </strong>

                                                <div className="score-bar">

                                                    <div
                                                        style={{
                                                            width: `${Math.min(
                                                                Number(
                                                                    transaction.risk_score || 0
                                                                ),
                                                                100
                                                            )}%`,
                                                        }}
                                                    ></div>

                                                </div>

                                            </div>

                                        </td>


                                        <td>

                                            <span
                                                className={`risk-badge ${
                                                    (
                                                        transaction.risk_level ||
                                                        "HIGH"
                                                    ).toLowerCase()
                                                }`}
                                            >

                                                {
                                                    transaction.risk_level ||
                                                    "HIGH"
                                                }

                                            </span>

                                        </td>


                                        <td>

                                            <span className="recommendation">

                                                {
                                                    transaction.recommendation ||
                                                    "MANUAL_REVIEW"
                                                }

                                            </span>

                                        </td>


                                        <td className="reason">

                                            {
                                                transaction.risk_reasons ||
                                                "Risk indicators detected"
                                            }

                                        </td>

                                    </tr>

                                )
                            )}

                        </tbody>

                    </table>

                </div>

            )}

        </div>
    );
};

export default TransactionTable;
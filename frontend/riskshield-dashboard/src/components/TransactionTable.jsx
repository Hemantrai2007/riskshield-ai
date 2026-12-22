const TransactionTable = ({
    transactions = [],
}) => {

    if (transactions.length === 0) {

        return (
            <div className="empty-state">
                No matching transactions found.
            </div>
        );

    }

    return (

        <div className="table-wrapper">

            <table>

                <thead>

                    <tr>
                        <th>Transaction</th>
                        <th>Date</th>
                        <th>Amount</th>
                        <th>Risk Score</th>
                        <th>Risk Level</th>
                        <th>Recommendation</th>
                        <th>Risk Reason</th>
                    </tr>

                </thead>

                <tbody>

                    {transactions.map((transaction, index) => {

                        const score = Math.min(
                            Number(transaction.risk_score || 0),
                            100
                        );

                        return (

                            <tr key={transaction.transaction_id || index}>

                                <td>
                                    <strong>#{transaction.transaction_id}</strong>
                                    {transaction.user_id && (
                                        <span className="sub-cell">
                                            {transaction.user_id}
                                        </span>
                                    )}
                                </td>

                                <td className="nowrap">
                                    {transaction.timestamp
                                        ? String(transaction.timestamp).slice(0, 10)
                                        : "—"}
                                </td>

                                <td>
                                    ₹
                                    {Number(transaction.amount || 0).toLocaleString(
                                        "en-IN",
                                        { minimumFractionDigits: 2 }
                                    )}
                                </td>

                                <td>
                                    <div className="score">
                                        <strong>{score.toFixed(1)}</strong>
                                        <div className="score-bar">
                                            <div style={{ width: `${score}%` }}></div>
                                        </div>
                                    </div>
                                </td>

                                <td>
                                    <span
                                        className={`risk-badge ${(
                                            transaction.risk_level || "HIGH"
                                        ).toLowerCase()}`}
                                    >
                                        {transaction.risk_level || "HIGH"}
                                    </span>
                                </td>

                                <td>
                                    <span
                                        className={`recommendation ${
                                            (transaction.recommendation || "")
                                                .toLowerCase()
                                        }`}
                                    >
                                        {transaction.recommendation || "MANUAL_REVIEW"}
                                    </span>
                                </td>

                                <td className="reason">
                                    {transaction.risk_reasons || "Risk indicators detected"}
                                </td>

                            </tr>

                        );

                    })}

                </tbody>

            </table>

        </div>

    );

};

export default TransactionTable;

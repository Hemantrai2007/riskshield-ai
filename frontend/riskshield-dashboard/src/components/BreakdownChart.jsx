import {
    Bar,
    BarChart,
    CartesianGrid,
    Legend,
    ResponsiveContainer,
    Tooltip,
    XAxis,
    YAxis,
} from "recharts";

const BreakdownChart = ({
    data = [],
    primaryKey = "transactions",
    primaryLabel = "Transactions",
    secondaryKey = "high_risk",
    secondaryLabel = "High risk",
    height = 280,
}) => {

    if (data.length === 0) {

        return (
            <div className="empty-state">
                No data available for this breakdown.
            </div>
        );

    }

    return (

        <div className="chart-container">

            <ResponsiveContainer width="100%" height={height}>

                <BarChart
                    data={data}
                    margin={{
                        top: 10,
                        right: 10,
                        left: 0,
                        bottom: 5,
                    }}
                >

                    <CartesianGrid strokeDasharray="3 3" />

                    <XAxis
                        dataKey="name"
                        tick={{ fontSize: 10 }}
                    />

                    <YAxis tick={{ fontSize: 10 }} />

                    <Tooltip />

                    <Legend wrapperStyle={{ fontSize: 11 }} />

                    <Bar
                        dataKey={primaryKey}
                        name={primaryLabel}
                        fill="#2563eb"
                        radius={[6, 6, 0, 0]}
                    />

                    {secondaryKey && (
                        <Bar
                            dataKey={secondaryKey}
                            name={secondaryLabel}
                            fill="#d92d20"
                            radius={[6, 6, 0, 0]}
                        />
                    )}

                </BarChart>

            </ResponsiveContainer>

        </div>

    );

};

export default BreakdownChart;

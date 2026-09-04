import {
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
} from "recharts";

const RiskChart = ({ data }) => {

    const chartData = [
        {
            name: "Low",
            transactions: Number(data?.LOW || 0),
        },
        {
            name: "Medium",
            transactions: Number(data?.MEDIUM || 0),
        },
        {
            name: "High",
            transactions: Number(data?.HIGH || 0),
        },
    ];

    return (
        <div className="chart-container">

            <ResponsiveContainer
                width="100%"
                height={300}
            >

                <BarChart
                    data={chartData}
                    margin={{
                        top: 10,
                        right: 10,
                        left: 0,
                        bottom: 5,
                    }}
                >

                    <CartesianGrid
                        strokeDasharray="3 3"
                    />

                    <XAxis
                        dataKey="name"
                    />

                    <YAxis />

                    <Tooltip
                        formatter={(value) =>
                            Number(value).toLocaleString()
                        }
                    />

                    <Bar
                        dataKey="transactions"
                        radius={[8, 8, 0, 0]}
                    />

                </BarChart>

            </ResponsiveContainer>

        </div>
    );
};

export default RiskChart;
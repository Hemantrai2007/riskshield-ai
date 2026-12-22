import {
    Area,
    AreaChart,
    CartesianGrid,
    ResponsiveContainer,
    Tooltip,
    XAxis,
    YAxis,
} from "recharts";

const shortDate = (value) => {

    const date = new Date(`${value}T00:00:00`);

    if (Number.isNaN(date.getTime())) {
        return value;
    }

    return date.toLocaleDateString("en-IN", {
        day: "2-digit",
        month: "short",
    });

};

const TrendChart = ({ data = [] }) => {

    const chartData = data.map((item) => ({
        ...item,
        label: shortDate(item.date),
    }));

    if (chartData.length === 0) {

        return (
            <div className="empty-state">
                No dated transactions to plot yet.
            </div>
        );

    }

    return (

        <div className="chart-container">

            <ResponsiveContainer
                width="100%"
                height={260}
            >

                <AreaChart
                    data={chartData}
                    margin={{
                        top: 10,
                        right: 10,
                        left: 0,
                        bottom: 5,
                    }}
                >

                    <CartesianGrid strokeDasharray="3 3" />

                    <XAxis
                        dataKey="label"
                        tick={{ fontSize: 10 }}
                        interval="preserveStartEnd"
                    />

                    <YAxis tick={{ fontSize: 10 }} />

                    <Tooltip
                        formatter={(value, name) => [
                            Number(value).toLocaleString("en-IN"),
                            name === "high_risk"
                                ? "High risk"
                                : "Transactions",
                        ]}
                    />

                    <Area
                        type="monotone"
                        dataKey="transactions"
                        stroke="#2563eb"
                        fill="#dbe7ff"
                        strokeWidth={2}
                    />

                    <Area
                        type="monotone"
                        dataKey="high_risk"
                        stroke="#d92d20"
                        fill="#fecdca"
                        strokeWidth={2}
                    />

                </AreaChart>

            </ResponsiveContainer>

        </div>

    );

};

export default TrendChart;

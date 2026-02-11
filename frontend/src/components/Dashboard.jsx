import React, { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer,
  Legend,
} from "recharts";

function Dashboard() {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Vite URL to work locally and on gh Pages
  const dataUrl = `${import.meta.env.BASE_URL}data/data_report.json`;

  useEffect(() => {
    async function fetchData() {
      try {
        const response = await fetch(dataUrl);
        if (!response.ok) {
          throw new Error(`Failed to fetch JSON: ${response.status}`);
        }
        const json = await response.json();
        setData(json);
      } catch (err) {
        console.error(err);
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }

    fetchData();
  }, [dataUrl]);

  if (loading) {
    return <p className="text-slate-600">Loading data...</p>;
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 text-red-700 p-4 rounded">
        <p className="font-semibold">Error loading data</p>
        <p className="text-sm">{error}</p>
        <p className="text-xs mt-2">
          Make sure the Python script has been executed and{" "}
          <code>frontend/public/data/data_report.json</code> exists.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Chart */}
      <section className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold mb-4 text-slate-800">
          Spending by Category
        </h2>
        <p className="text-sm text-slate-500 mb-4">
          This chart shows total spending per category and the monthly budget for each one
        </p>

        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={data}
              margin={{ top: 10, right: 20, left: 0, bottom: 40 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis
                dataKey="category_name"
                tick={{ fontSize: 12 }}
                height={60}
              />
              <YAxis
                tick={{ fontSize: 12 }}
                label={{
                  value: "Amount",
                  angle: -90,
                  position: "insideLeft",
                  offset: 10,
                  style: { fontSize: 12 },
                }}
              />
              <Tooltip />
              <Legend />
              <Bar
                dataKey="total_spent"
                name="Total Spent"
                fill="#3b82f6"
                radius={[4, 4, 0, 0]}
              />
              <Bar
                dataKey="monthly_budget"
                name="Monthly Budget"
                fill="#a855f7"
                radius={[4, 4, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </section>

      {/* Raw SQL results table */}
      <section className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold mb-4 text-slate-800">
          SQL Processed Results
        </h2>
        <p className="text-sm text-slate-500 mb-4">
          (INNER JOIN, GROUP BY, HAVING, SUM, AVG).
        </p>

        <div className="overflow-x-auto">
          <table className="min-w-full text-sm border border-slate-200">
            <thead className="bg-slate-50">
              <tr>
                <th className="px-3 py-2 border-b text-left">Category</th>
                <th className="px-3 py-2 border-b text-right">Monthly Budget</th>
                <th className="px-3 py-2 border-b text-right">Total Spent</th>
                <th className="px-3 py-2 border-b text-right">Avg Transaction</th>
                <th className="px-3 py-2 border-b text-right">Remaining Budget</th>
                <th className="px-3 py-2 border-b text-right">% Usage</th>
              </tr>
            </thead>
            <tbody>
              {data.map((row) => (
                <tr key={row.category_id} className="hover:bg-slate-50">
                  <td className="px-3 py-2 border-b">{row.category_name}</td>
                  <td className="px-3 py-2 border-b text-right">
                    {row.monthly_budget.toFixed(2)}
                  </td>
                  <td className="px-3 py-2 border-b text-right">
                    {row.total_spent.toFixed(2)}
                  </td>
                  <td className="px-3 py-2 border-b text-right">
                    {row.avg_transaction_amount.toFixed(2)}
                  </td>
                  <td className="px-3 py-2 border-b text-right">
                    {row.remaining_budget.toFixed(2)}
                  </td>
                  <td className="px-3 py-2 border-b text-right">
                    {row.budget_usage_percentage.toFixed(2)}%
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

export default Dashboard;

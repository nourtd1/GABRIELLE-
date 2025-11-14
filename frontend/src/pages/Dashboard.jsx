import { useEffect, useState } from "react";

import { api } from "../services/api";
import ChartCard from "../components/ChartCard";

function Dashboard() {
  const [summary, setSummary] = useState({ farms: 0, sales: 0, expenses: 0 });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchData() {
      try {
        const farmsResponse = await api.get("/farms");
        const farms = farmsResponse.data;
        let salesTotal = 0;
        let expensesTotal = 0;
        if (farms.length) {
          const farmId = farms[0].id;
          const salesResponse = await api.get(`/sales/farm/${farmId}`);
          const expensesResponse = await api.get(`/expenses/farm/${farmId}`);
          salesTotal = salesResponse.data.reduce((sum, item) => sum + item.amount, 0);
          expensesTotal = expensesResponse.data.reduce((sum, item) => sum + item.amount, 0);
        }
        setSummary({ farms: farms.length, sales: salesTotal, expenses: expensesTotal });
      } catch (error) {
        console.warn("Dashboard offline fallback", error.message);
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  if (loading) {
    return <p>Loading...</p>;
  }

  const chartData = [
    { label: "Sales", value: summary.sales },
    { label: "Expenses", value: summary.expenses },
  ];

  return (
    <div className="p-6 grid gap-4">
      <h1 className="text-xl font-semibold">Dashboard</h1>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white shadow p-4 rounded">Farms: {summary.farms}</div>
        <div className="bg-white shadow p-4 rounded">Sales (RWF): {summary.sales}</div>
        <div className="bg-white shadow p-4 rounded">Expenses (RWF): {summary.expenses}</div>
      </div>
      <ChartCard title="Financial Flow" data={chartData} />
    </div>
  );
}

export default Dashboard;

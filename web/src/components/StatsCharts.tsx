"use client";

import { BarChart, Bar, PieChart, Pie, Cell, ResponsiveContainer, XAxis, YAxis, Tooltip, Legend } from "recharts";

// Mock 데이터
const viewBandData = [
  { name: "0-10k", value: 6000, percentage: 50 },
  { name: "10k-100k", value: 4200, percentage: 35 },
  { name: "100k-1M", value: 1320, percentage: 11 },
  { name: "1M-10M", value: 435, percentage: 3.6 },
  { name: "10M+", value: 45, percentage: 0.4 },
];

const monthlyData = [
  { month: "7월", views: 32000000, growth: -3.4 },
  { month: "8월", views: 32700000, growth: 2.1 },
  { month: "9월", views: 34400000, growth: 5.2 },
  { month: "10월", views: 37400000, growth: 8.7 },
  { month: "11월", views: 43100000, growth: 15.3 },
];

const formatTypeData = [
  { name: "Tutorial", value: 42, color: "#ef4444" },
  { name: "Review", value: 28, color: "#f97316" },
  { name: "Challenge", value: 18, color: "#eab308" },
  { name: "POV", value: 12, color: "#22c55e" },
];

const COLORS = ["#ef4444", "#f97316", "#eab308", "#22c55e", "#3b82f6"];

export default function StatsCharts() {
  return (
    <div className="space-y-6">
      {/* 조회수 밴드별 분포 */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6">
        <h3 className="text-lg font-semibold mb-4 text-gray-900 dark:text-white">
          📊 조회수 밴드별 분포
        </h3>
        <ResponsiveContainer width="100%" height={250}>
          <BarChart data={viewBandData}>
            <XAxis
              dataKey="name"
              stroke="#888888"
              fontSize={12}
            />
            <YAxis
              stroke="#888888"
              fontSize={12}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "#1f2937",
                border: "none",
                borderRadius: "8px",
                color: "#fff"
              }}
            />
            <Bar dataKey="value" fill="#ef4444" radius={[8, 8, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* 월별 조회수 추이 */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6">
        <h3 className="text-lg font-semibold mb-4 text-gray-900 dark:text-white">
          📈 월별 조회수 추이
        </h3>
        <ResponsiveContainer width="100%" height={250}>
          <BarChart data={monthlyData}>
            <XAxis
              dataKey="month"
              stroke="#888888"
              fontSize={12}
            />
            <YAxis
              stroke="#888888"
              fontSize={12}
              tickFormatter={(value) => `${(value / 1000000).toFixed(0)}M`}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "#1f2937",
                border: "none",
                borderRadius: "8px",
                color: "#fff"
              }}
              formatter={(value: any) => [
                `${(value / 1000000).toFixed(1)}M 회`,
                "조회수"
              ]}
            />
            <Bar dataKey="views" fill="#f97316" radius={[8, 8, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* 포맷 유형별 비중 */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6">
        <h3 className="text-lg font-semibold mb-4 text-gray-900 dark:text-white">
          🎬 상위 1% 영상 포맷 분포
        </h3>
        <ResponsiveContainer width="100%" height={250}>
          <PieChart>
            <Pie
              data={formatTypeData}
              cx="50%"
              cy="50%"
              labelLine={false}
              label={({ name, value }) => `${name} ${value}%`}
              outerRadius={80}
              fill="#8884d8"
              dataKey="value"
            >
              {formatTypeData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{
                backgroundColor: "#1f2937",
                border: "none",
                borderRadius: "8px",
                color: "#fff"
              }}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

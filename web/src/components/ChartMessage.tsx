"use client";

import { BarChart, Bar, PieChart, Pie, ResponsiveContainer, XAxis, YAxis, Tooltip, Cell, Legend } from "recharts";

interface ChartData {
  type: 'bar' | 'pie' | 'line';
  data: any[];
  title?: string;
}

interface ChartMessageProps {
  chartData: ChartData;
}

const COLORS = ['#ef4444', '#f97316', '#eab308', '#22c55e', '#3b82f6', '#8b5cf6'];

export default function ChartMessage({ chartData }: ChartMessageProps) {
  if (!chartData || !chartData.data || chartData.data.length === 0) return null;

  const { type, data, title } = chartData;

  return (
    <div className="mt-3 bg-white p-4 rounded-lg border border-gray-200">
      {title && (
        <h4 className="text-sm font-semibold mb-3 text-gray-900">
          {title}
        </h4>
      )}

      <ResponsiveContainer width="100%" height={250}>
        {type === 'bar' && (
          <BarChart data={data} margin={{ top: 10, right: 10, left: 10, bottom: 20 }}>
            <XAxis
              dataKey={data[0]?.name ? "name" : data[0]?.month ? "month" : "name"}
              stroke="#374151"
              fontSize={12}
              fontWeight={600}
              tick={{ fill: '#1f2937' }}
              tickLine={{ stroke: '#374151' }}
              axisLine={{ stroke: '#374151' }}
            />
            <YAxis
              stroke="#374151"
              fontSize={12}
              fontWeight={500}
              tick={{ fill: '#1f2937' }}
              tickLine={{ stroke: '#374151' }}
              axisLine={{ stroke: '#374151' }}
              tickFormatter={(value) => {
                if (value >= 1000000) return `${(value / 1000000).toFixed(0)}M`;
                if (value >= 1000) return `${(value / 1000).toFixed(0)}k`;
                return value;
              }}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "#ffffff",
                border: "1px solid #e5e7eb",
                borderRadius: "8px",
                color: "#1f2937",
                fontSize: "12px",
                fontWeight: 500,
                boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)"
              }}
              labelStyle={{ color: "#1f2937", fontWeight: 600 }}
              itemStyle={{ color: "#374151" }}
              formatter={(value: any, name: string) => {
                if (name === 'views' && value >= 1000000) {
                  return [`${(value / 1000000).toFixed(1)}M 회`, '조회수'];
                }
                if (typeof value === 'number' && value >= 1000) {
                  return [`${value.toLocaleString()}개`, '영상 수'];
                }
                return [value, name];
              }}
            />
            <Bar
              dataKey={data[0]?.value ? "value" : data[0]?.views ? "views" : "value"}
              radius={[4, 4, 0, 0]}
            >
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Bar>
          </BarChart>
        )}

        {type === 'pie' && (
          <PieChart>
            <Pie
              data={data}
              cx="50%"
              cy="50%"
              labelLine={false}
              label={({ name, value }) => `${name} ${value}%`}
              outerRadius={70}
              fill="#8884d8"
              dataKey="value"
            >
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{
                backgroundColor: "#ffffff",
                border: "1px solid #e5e7eb",
                borderRadius: "8px",
                color: "#1f2937",
                fontSize: "12px",
                fontWeight: 500,
                boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)"
              }}
              labelStyle={{ color: "#1f2937", fontWeight: 600 }}
              itemStyle={{ color: "#374151" }}
              formatter={(value: any) => [`${value}%`, '비중']}
            />
          </PieChart>
        )}
      </ResponsiveContainer>
    </div>
  );
}

"use client";

import { useState, useEffect } from "react";
import apiClient, { StatsOverview as StatsData } from "@/lib/api";

export default function StatsOverview() {
  const [stats, setStats] = useState<StatsData | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        setIsLoading(true);
        const data = await apiClient.getStatsOverview();
        setStats(data);
      } catch (err: any) {
        setError(err.message);
      } finally {
        setIsLoading(false);
      }
    };

    fetchStats();
  }, []);

  if (isLoading) {
    return (
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6">
        <div className="animate-pulse space-y-4">
          <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-3/4"></div>
          <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-1/2"></div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6">
        <p className="text-red-500">오류: {error}</p>
      </div>
    );
  }

  const formatNumber = (num: number) => {
    return new Intl.NumberFormat("ko-KR").format(num);
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6">
      <h2 className="text-lg font-semibold mb-4 text-gray-900 dark:text-white">
        📊 전체 통계
      </h2>

      <div className="space-y-4">
        <div className="border-l-4 border-red-500 pl-4">
          <p className="text-sm text-gray-600 dark:text-gray-400">총 영상 수</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">
            {formatNumber(stats?.total_videos || 0)}
          </p>
        </div>

        <div className="border-l-4 border-orange-500 pl-4">
          <p className="text-sm text-gray-600 dark:text-gray-400">총 조회수</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">
            {formatNumber(stats?.total_views || 0)}
          </p>
        </div>

        <div className="border-l-4 border-yellow-500 pl-4">
          <p className="text-sm text-gray-600 dark:text-gray-400">평균 조회수</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">
            {formatNumber(Math.round(stats?.avg_views || 0))}
          </p>
        </div>

        <div className="border-l-4 border-green-500 pl-4">
          <p className="text-sm text-gray-600 dark:text-gray-400">
            총 크리에이터 수
          </p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">
            {formatNumber(stats?.total_creators || 0)}
          </p>
        </div>
      </div>
    </div>
  );
}

"use client";

import { useState, useEffect } from "react";
import apiClient from "@/lib/api";

interface ExampleQuestionsProps {
  onQuestionSelect: (question: string) => void;
}

export default function ExampleQuestions({ onQuestionSelect }: ExampleQuestionsProps) {
  const [examples, setExamples] = useState<Record<string, string[]>>({});
  const [selectedCategory, setSelectedCategory] = useState<string>("basic");

  useEffect(() => {
    const fetchExamples = async () => {
      try {
        const data = await apiClient.getExampleQuestions();
        setExamples(data);
      } catch (error) {
        console.error("Failed to fetch examples:", error);
      }
    };

    fetchExamples();
  }, []);

  const categories = {
    basic: "기본 통계",
    distribution: "조회수 분포",
    time_series: "시계열 분석",
    format: "포맷 분석",
    regional: "지역별 분석",
    creator: "크리에이터 분석",
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-4">
      <h2 className="text-lg font-semibold mb-4 text-gray-900 dark:text-white">
        📝 예제 질문
      </h2>

      {/* Category Tabs */}
      <div className="flex flex-wrap gap-2 mb-4">
        {Object.entries(categories).map(([key, label]) => (
          <button
            key={key}
            onClick={() => setSelectedCategory(key)}
            className={`px-3 py-1 text-sm rounded-lg transition ${
              selectedCategory === key
                ? "bg-red-500 text-white"
                : "bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-300 dark:hover:bg-gray-600"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {/* Questions List */}
      <div className="space-y-2">
        {examples[selectedCategory]?.map((question, index) => (
          <button
            key={index}
            onClick={() => onQuestionSelect(question)}
            className="w-full text-left px-3 py-2 text-sm bg-gray-100 dark:bg-gray-700 hover:bg-red-50 dark:hover:bg-gray-600 rounded-lg transition text-gray-700 dark:text-gray-300"
          >
            {question}
          </button>
        ))}
      </div>
    </div>
  );
}

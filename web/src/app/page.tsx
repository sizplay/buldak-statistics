"use client";

import { useState } from "react";
import ChatInterface from "@/components/ChatInterface";
import ExampleQuestions from "@/components/ExampleQuestions";
import StatsOverview from "@/components/StatsOverview";

export default function Home() {
  const [selectedQuestion, setSelectedQuestion] = useState<string>("");

  return (
    <div className="min-h-screen bg-gradient-to-br from-red-50 to-orange-50 dark:from-gray-900 dark:to-gray-800">
      <main className="container mx-auto px-6 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left: Stats Overview & Charts */}
          <div className="lg:col-span-1 space-y-6">
            <StatsOverview />
            <ExampleQuestions onQuestionSelect={setSelectedQuestion} />
          </div>

          {/* Right: Chat Interface */}
          <div className="lg:col-span-2">
            <ChatInterface initialQuestion={selectedQuestion} />
          </div>
        </div>

      </main>
    </div>
  );
}

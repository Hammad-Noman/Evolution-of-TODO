"use client";

import { Button } from "@/components/ui/button";
import { useState } from "react";

export default function TestPage() {
  const [count, setCount] = useState(0);

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <div className="space-y-4 text-center">
        <h1 className="text-2xl font-bold">Button Test Page</h1>
        <p>Count: {count}</p>
        <Button onClick={() => setCount(count + 1)}>
          Click Me ({count})
        </Button>
        <Button onClick={() => alert("Button works!")}>
          Test Alert
        </Button>
        <Button onClick={() => console.log("Console test")}>
          Test Console
        </Button>
      </div>
    </div>
  );
}

import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";

import { MetricCard } from "@/components/metric-card";

describe("MetricCard", () => {
  it("renders the key metric content", () => {
    render(
      <MetricCard
        metric={{
          label: "Network Health",
          value: "96%",
          helper: "Composite service health",
          tone: "success",
          change: "+1.2",
        }}
      />,
    );
    expect(screen.getByText("Network Health")).toBeInTheDocument();
    expect(screen.getByText("96%")).toBeInTheDocument();
  });
});

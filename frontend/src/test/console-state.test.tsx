import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";

import { ConsoleState, TableEmptyState } from "@/components/console-state";

describe("ConsoleState", () => {
  it("renders error copy and invokes the retry action", () => {
    const onAction = vi.fn();
    render(
      <ConsoleState
        tone="error"
        title="Dashboard unavailable"
        description="The overview request failed."
        actionLabel="Retry"
        onAction={onAction}
      />,
    );

    expect(screen.getByText("Dashboard unavailable")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Retry" }));
    expect(onAction).toHaveBeenCalledTimes(1);
  });
});

describe("TableEmptyState", () => {
  it("renders empty-state guidance", () => {
    render(<TableEmptyState title="No incidents" description="The queue is clear." />);
    expect(screen.getByText("No incidents")).toBeInTheDocument();
    expect(screen.getByText("The queue is clear.")).toBeInTheDocument();
  });
});

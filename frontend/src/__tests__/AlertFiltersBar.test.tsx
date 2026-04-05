import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import AlertFiltersBar from "../components/AlertFiltersBar";
import type { AlertFilters } from "../types";


const filters: AlertFilters = {
  source_system: "",
  severity_normalized: "",
  risk_level: "",
  status: "",
  user_email: "",
  start_date: "",
  end_date: "",
};


describe("AlertFiltersBar", () => {
  it("updates values and applies filters", () => {
    const onChange = vi.fn();
    const onApply = vi.fn();
    const onReset = vi.fn();

    render(<AlertFiltersBar filters={filters} onChange={onChange} onApply={onApply} onReset={onReset} />);

    fireEvent.change(screen.getByLabelText("Source"), { target: { value: "strac" } });
    expect(onChange).toHaveBeenCalledWith({ ...filters, source_system: "strac" });

    fireEvent.change(screen.getByLabelText("User email"), { target: { value: "ava" } });
    expect(onChange).toHaveBeenCalledWith({ ...filters, user_email: "ava" });

    fireEvent.click(screen.getByRole("button", { name: "Apply filters" }));
    expect(onApply).toHaveBeenCalledTimes(1);

    fireEvent.click(screen.getByRole("button", { name: "Reset" }));
    expect(onReset).toHaveBeenCalledTimes(1);
  });
});

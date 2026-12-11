import { reorderedIds, type Category } from "./model";

const c = (id: string, position: number, archived = false): Category => ({
  id, kind: "expense_category", name: id, position, archived, icon: "tag", color: "slate",
});

describe("RF-02.6 reorder keeps archived categories in place", () => {
  const all = [c("a", 0), c("x", 1, true), c("b", 2), c("c", 3), c("y", 4, true)];

  it("rf_02_6 swaps with the nearest active neighbour, skipping archived ones", () => {
    expect(reorderedIds(all, "expense_category", "a", 1)).toEqual(["b", "x", "a", "c", "y"]);
    expect(reorderedIds(all, "expense_category", "b", -1)).toEqual(["b", "x", "a", "c", "y"]);
    expect(reorderedIds(all, "expense_category", "b", 1)).toEqual(["a", "x", "c", "b", "y"]);
  });

  it("rf_02_6 returns null at the ends of the active list", () => {
    expect(reorderedIds(all, "expense_category", "a", -1)).toBeNull();
    expect(reorderedIds(all, "expense_category", "c", 1)).toBeNull();
  });
});

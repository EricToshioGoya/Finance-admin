import enUS from "./en-US.json";
import ptBR from "./pt-BR.json";

type Tree = { [key: string]: string | Tree };

function flatten(tree: Tree, prefix = ""): Map<string, string> {
  const out = new Map<string, string>();
  for (const [key, value] of Object.entries(tree)) {
    const path = prefix ? `${prefix}.${key}` : key;
    if (typeof value === "string") out.set(path, value);
    else for (const [k, v] of flatten(value, path)) out.set(k, v);
  }
  return out;
}

describe("RNF-10 translations", () => {
  it("rnf_10 every key exists in pt-BR and en-US with a non-empty text", () => {
    const en = flatten(enUS);
    const pt = flatten(ptBR);
    expect([...pt.keys()].sort()).toEqual([...en.keys()].sort());
    for (const [key, text] of [...en, ...pt]) {
      expect(text.trim(), key).not.toBe("");
    }
  });
});

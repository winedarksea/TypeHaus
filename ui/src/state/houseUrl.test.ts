import { BUNDLED_HOUSES } from "../engine/bundledHouses.mjs";
import { houseFromSearch, houseHref } from "./houseUrl";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(message);
}

export function runHouseUrlTests(): void {
  assert(BUNDLED_HOUSES[0].id === "catlin", "Catlin is the default house");
  assert(houseFromSearch("").id === "catlin", "no param is the default");
  assert(houseFromSearch("?house=nope").id === "catlin", "an unknown id is the default");
  assert(houseFromSearch("?mode=3d&house=starter").id === "starter", "the param picks the house");

  const from = "https://x.test/app/?mode=3d&show=framing&lens=air&storey=attic&hideLevels=a,b"
    + "&sheet=A-101&note=n.md&house=catlin#/here";
  const to = new URL(houseHref(from, "starter"));
  assert(to.searchParams.get("house") === "starter", "sets the house");
  assert(to.searchParams.get("mode") === "3d" && to.searchParams.get("show") === "framing"
    && to.searchParams.get("lens") === "air" && to.hash === "#/here", "keeps how it is viewed");
  for (const key of ["storey", "hideLevels", "sheet", "note"]) {
    assert(!to.searchParams.has(key), `drops ${key}, which names something in the old house`);
  }
  assert(houseHref("https://x.test/app/?house=starter", null) === "https://x.test/app/",
    "a picked folder has no house in the URL");
}

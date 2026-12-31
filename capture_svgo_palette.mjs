// Reproduce the two pinned SVGO candidates using one source asset per config.
// Run by importing the installed, pinned package from an explicit module path.
import fs from "node:fs";
import path from "node:path";
import {pathToFileURL} from "node:url";
const [modulePath, outputDir] = process.argv.slice(2);
if (!modulePath || !outputDir) throw Error("SVGO node module entry and output directory required");
const {optimize} = await import(pathToFileURL(path.resolve(modulePath)));
const source = fs.readFileSync(new URL("./examples/palette-context/asset.svg", import.meta.url), "utf8");
for (const [name,config] of [
  ["default",{}],
  ["preserve-ids",{plugins:[{name:"preset-default",params:{overrides:{cleanupIds:false}}}]}]
]) {
  const result=optimize(source,config).data;
  fs.writeFileSync(path.join(outputDir,name+".svg"),result);
}

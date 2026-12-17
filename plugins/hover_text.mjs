// MyST plugin for the book's hover text (uw-cryo/3D_CRS_Transformation_Resources#59).
//
// 1. The {epsg} role, for EPSG codes: {epsg}`7912` or {epsg}`6318+5703`.
// Renders the code as `EPSG:7912` in monospace, with a hover description from
// pyproj (`Geographic 3D CRS: ITRF2014 (3D)`) and a link to epsg.io.
// The descriptions come from epsg_codes.json, written by epsg_codes.py
// (`pixi run epsg-codes`). Every {epsg} code on a page gets its hover text.
//
// 2. A transform for the acronyms in myst.yml (`abbreviations:`). Each acronym
// keeps its hover text only on its first appearance in each section; later
// appearances are left as plain text.

import { readFileSync } from 'node:fs';

const descriptions = JSON.parse(
  readFileSync(new URL('./epsg_codes.json', import.meta.url), 'utf-8'),
);

const epsgRole = {
  name: 'epsg',
  doc: 'An EPSG code with its pyproj description on hover and a link to epsg.io.',
  body: { type: String, required: true },
  run(data, vfile) {
    const code = data.body.trim().replace(/^EPSG:/i, '');
    const label = { type: 'inlineCode', value: `EPSG:${code}` };
    // epsg.io writes compound codes with a hyphen: 6318-5703
    const url = `https://epsg.io/${code.replace('+', '-')}`;
    const title = descriptions[code];
    if (!title) {
      vfile.message(
        `No description for EPSG:${code} in plugins/epsg_codes.json; run \`pixi run epsg-codes\``,
        data.node,
      );
      return [{ type: 'link', url, children: [label] }];
    }
    return [
      { type: 'link', url, children: [{ type: 'abbreviation', title, epsg: true, children: [label] }] },
    ];
  },
};

// Runs in the "project" stage, after mystmd has turned the acronyms from
// myst.yml into abbreviation nodes (that happens at the end of the "document"
// stage). Walks the page in document order. A heading of any level starts a
// new section. Abbreviation nodes in a heading are replaced by their children,
// so the hover text goes on the first appearance in the section's text. Within
// a section, every abbreviation node after the first with the same title is
// replaced by its children. The {epsg} codes are left alone.
function firstAbbreviationPerSection(tree) {
  let seen = new Set();
  const walk = (node, inHeading) => {
    if (!node.children) return;
    node.children = node.children.flatMap((child) => {
      if (child.type === 'heading') seen = new Set();
      const childInHeading = inHeading || child.type === 'heading';
      if (child.type === 'abbreviation' && !child.epsg) {
        if (inHeading || seen.has(child.title)) {
          child.children?.forEach((c) => walk(c, inHeading));
          return child.children ?? [];
        }
        seen.add(child.title);
      }
      walk(child, childInHeading);
      return [child];
    });
  };
  walk(tree, false);
}

const firstAbbreviationTransform = {
  name: 'first-abbreviation-per-section',
  doc: 'Keep acronym hover text only on the first appearance of each acronym in a section.',
  stage: 'project',
  plugin: () => (tree) => firstAbbreviationPerSection(tree),
};

const plugin = {
  name: 'Hover text',
  roles: [epsgRole],
  transforms: [firstAbbreviationTransform],
};

export default plugin;

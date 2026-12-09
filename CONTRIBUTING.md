# Contributing Guide

Contributions are welcome here!

- Report problems, suggest clarifications or submit ideas for new content as a [GitHub Issue](https://github.com/uw-cryo/3D_CRS_Transformation_Resources/issues). The rest of this document details suggestions for making changes to the existing code.

## Fork this repository

We recommend first forking this repository and creating a local copy:

```
git clone https://github.com/YOURACCOUNT/3D_CRS_Transformation_Resources.git
cd 3D_CRS_Transformation_Resources
```

## Set up a software environment

You can recreate the software environment that we use to run all the examples in this online book with [Pixi](https://pixi.sh/latest/installation/)

```
pixi shell
gdal --version
```


## Add content

Develop your new content on a branch. See [MyST Docs](https://mystmd.org/guide) for guides on adding `.md`, `.ipynb` and other content.

```
git checkout -b newcontent
```

### EPSG codes and acronyms

In text, write an EPSG code with the `{epsg}` role: ``{epsg}`7912` `` or ``{epsg}`6318+5703` ``. The page shows `EPSG:7912` with its pyproj description on hover (`Geographic 3D CRS: ITRF2014 (3D)`) and a link to epsg.io, so the text does not need the CRS name next to the code. Leave codes in code blocks, in commands and in headings as plain text.

When you add a code that no page used before, run `pixi run epsg-codes` and commit `plugins/epsg_codes.json` with the page. The build warns about any code without a description.

The acronyms under `abbreviations` in `myst.yml` get their hover text on their first appearance in each section. Headings do not get it.

## Preview your changes

MyST will execute notebooks and render HTML pages for the website. Be sure to fix any execution errors and preview the website in your web browser to make sure everything looks good!

```
pixi run serve
```

NOTE: you can also run `pixi run build` to build without opening a server and browser window.

Happy with how things look? Finally, open a pull request to merge your changes:

## Open a pull request

```
git add .
git commit -m "added pages x,y and improved z"
git push
```

Follow the link reported in a terminal to open a pull request!

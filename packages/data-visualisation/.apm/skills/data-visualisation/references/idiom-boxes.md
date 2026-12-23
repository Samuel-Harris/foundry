# Idiom boxes

The book's idiom boxes and system boxes, quoted exactly, with the page each is printed on. Where an idiom has no box, or the section files lack a defining sentence, that sentence is quoted instead. `lookup.md` gives the section that discusses each idiom.

<a id="3d-perspective"></a>

## 3D Perspective

- System Cone Trees [p.353]
- **What: Data.** Tree. [p.353]
- **How: Encode.** 3D node–link layout. [p.353]
- **How: Reduce.** Embed: distort with 3D perspective; single global focus region. [p.353]
- **Scale.** Nodes: thousands. [p.353]

<a id="adjacency-matrix-view"></a>

## Adjacency Matrix View

- **What: Data.** Network. [p.234]
- **What: Derived.** Table: network nodes as keys, link status between two nodes as values. [p.234]
- **How: Encode.** Area marks in 2D matrix alignment. [p.234]
- **Scale.** Nodes: 1000. Links: one milllion. [p.234]

<a id="animated-transitions"></a>

## Animated Transitions

- **What: Data.** Compound network. [p.274]
- **How: Manipulate.** Change with animated transition. Navigate between aggregation levels. [p.274]

<a id="bar-charts"></a>

## Bar Charts

- **What: Data.** Table: one quantitative value attribute, one categorical key attribute. [p.176]
- **How: Encode.** Line marks, express value attribute with aligned vertical position, separate key attribute with horizontal position. [p.176]
- **Why: Task.** Lookup and compare values. [p.176]
- **Scale.** Key attribute: dozens to hundreds of levels. [p.176]

<a id="birds-eye-maps"></a>

## Bird’s-Eye Maps

- **What: Data.** Geographic. [p.296]
- **How: Encode.** Use given. [p.296]
- **How: Facet.** Partition into two views with same encoding, overview–detail. [p.296]
- **How: Reduce.** Navigate. [p.296]

<a id="boxplot-charts"></a>

## Boxplot Charts

- **What: Data.** Table: many quantitative value attributes. [p.335]
- **What: Derived.** Five quantitative attributes for each original attribute, representing its distribution. [p.335]
- **Why: Tasks.** Characterize distribution; find outliers, extremes, averages; identify skew. [p.335]
- **How: Encode.** One glyph per original attribute expressing derived attribute values using vertical spatial position, with 1D list alignment of glyphs into separated with horizontal spatial position. [p.335]
- **How: Reduce.** Item aggregation. [p.335]
- **Scale.** Items: unlimited. Attributes: dozens. [p.335]

<a id="cartographic-layering"></a>

## Cartographic Layering

- **What: Data.** Geographic [p.315]
- **How: Encode.** Area marks for regions (water, parks, other land), line marks for roads, categorical colormap. [p.315]
- **How: Facet.** Superimpose: static layers distinguished with color saturation, color luminance, and size channels. [p.315]

<a id="cerebral"></a>

## Cerebral

- **What: Data.** Multidimensional table: one categorical key attribute (gene), one categorical key attribute (condition), one quantitative value attribute (gene activity at condition). Network: nodes (genes), links (known interaction between genes), one ordered attribute on nodes: location within cell of interaction. [p.300]
- **What: Derived.** One quantitative value attribute (difference between measurements for two partitions). [p.300]
- **How: Encode.** Node–link network using connection marks, vertical spatial position expressing interaction location, containment marks for coregulated gene groups, diverging colormap. Small-multiple network views aligned in matrix. Parallel coordinates. [p.300]
- **How: Facet.** Partition: small multiple views partitioned on condition, and multiform views. Coordinate: linked highlighting and navigation. [p.300]

<a id="choropleth-map"></a>

## Choropleth Map

- **What: Data.** Geographic geometry data. Table with one quantitative attribute per region. [p.206]
- **How: Encode.** Space: use given geometry for area mark boundaries. Color: sequential segmented colormap. [p.206]
- "A choropleth map shows a quantitative attribute encoded as color over regions delimited as area marks, where the shape of each region is determined by using given geometry." [p.206]

<a id="cluster-calendar-time-series-vis"></a>

## Cluster–Calendar Time-Series Vis

- "There are few enough of these aggregate curves that they can all be superimposed in the same 2D image without excessive visual clutter. Direct comparison between the curve heights at all times of the day is easy because there is no perspective distortion or occlusion." [p.152]

<a id="cluster-heatmaps"></a>

## Cluster Heatmaps

- **What: Derived.** Two cluster hierarchies for table rows and columns. [p.185]
- **How: Encode.** Heatmap: 2D matrix alignment, ordered by both cluster hierarchies. Dendrogram: connection line marks for parent–child relationships in tree. [p.185]
- "A dendrogram is a visual encoding of tree data with the leaves aligned so that the interior branch heights are easy to compare." [p.185]

<a id="constrained-navigation"></a>

## Constrained Navigation

- "In contrast, constrained navigation idioms have some kind of limit on the possible motion of the camera." [p.282]

<a id="context-preserving-visual-links"></a>

## Context-Preserving Visual Links

- **What: Data.** Any data. [p.278]
- **How: Encode.** Any encoding. Highlight with link marks connecting items across views. [p.278]
- **How: Manipulate.** Select any element. [p.278]
- **How: Coordinate.** Juxtaposed multiple views. [p.278]
- "Figure 11.6 shows the idiom of context-preserving visual links, where links are drawn as curves that are carefully routed between existing elements in a vis [Steinberger et al. 11]." [p.278]

<a id="continuous-scatterplots"></a>

## Continuous Scatterplots

- **What: Data.** Table: two quantitative value attributes. [p.333]
- **What: Derived.** Derived table: two ordered key attributes (x, y pixel locations), one quantitative attribute (overplot density). [p.333]
- **How: Encode.** Dense space-filling 2D matrix alignment, sequential categorical hue + ordered luminance colormap. [p.333]
- **How: Reduce.** Item aggregation. [p.333]

<a id="curvature-channel"></a>

## Curvature Channel

- "The curvature channel is not very accurate, and it can only be used with line marks." [p.263]

<a id="dense-software-overviews"></a>

## Dense Software Overviews

- **What: Data.** Text with numbered lines (source code, test results log). [p.199]
- **What: Derived.** Two quantitative attributes (test execution results). [p.199]
- **How: Encode.** Dense layout. Spatial position and line length from text ordering. Color channels of hue and brightness. [p.199]
- **Why: Task.** Locate faults, summarize results and coverage. [p.199]
- **Scale.** Lines of text: ten thousand. [p.199]
- **How: Facet.** Same encoding, same dataset, global overview with detail showing subset of data, different resolutions, linking with color. [p.199]
- **How: Reduce.** Detail: filter to local neighborhood of selection [p.199]

<a id="dimensionality-reduction-for-document-collections"></a>

## Dimensionality Reduction for Document Collections

- **What: Data.** Text document collection. [p.344]
- **What: Derived.** Table with 10,000 attributes. [p.344]
- **What: Derived.** Table with two attributes. [p.344]
- **How: Encode.** Scatterplot, colored by conjectured clustering. [p.344]
- **How: Reduce.** Attribute aggregation (dimensionality reduction) with MDS. [p.344]
- **Scale.** Original attributes: 10,000. Derived attributes: two. Items: 100,000. [p.344]

<a id="doitrees-revisited"></a>

## DOITrees Revisited

- **What: Data.** Tree. [p.350]
- **How: Encode.** Node–link layout. [p.350]
- **How: Reduce.** Embed: elide, multiple foci. [p.350]
- **Scale.** Nodes: hundreds of thousands. [p.350]

<a id="dosfa"></a>

## DOSFA

- **What: Data.** Table: many value attributes. [p.329]
- **How: Encode.** Star plots. [p.329]
- **How: Facet.** Small multiples with matrix alignment. [p.329]
- **How: Reduce.** Attribute filtering. [p.329]

<a id="dot-charts"></a>

## Dot Charts

- **What: Data.** Table: one quantitative value attribute, one ordered key attribute. [p.180]
- **How: Encode.** Express value attribute with aligned vertical position and point marks. Separate/order into horizontal regions by key attribute. [p.180]
- Note: The text describes a categorical key; the box and the example use an ordered one (year) [p.180].

<a id="ellipsoid-tensor-glyphs"></a>

## Ellipsoid Tensor Glyphs

- **What: Data.** Spatial field: 3D tensor field. [p.221]
- **What: Derived.** Three quantitative attributes: tensor shape. Three vectors: tensor orientation. [p.221]
- **How: Encode.** Glyph showing six derived attributes, color and opacity according to cluster. [p.221]
- "Tensor quantities can be naturally decomposed into orientation and shape information; these quantities can be visually encoded with a 3D glyph." [p.219]

<a id="exploratory-data-visualizer-edv"></a>

## Exploratory Data Visualizer (EDV)

- **What: Data.** Tables. [p.294]
- **How: Encode.** Bar charts, scatterplots, and histograms. [p.294]
- **How: Facet.** Partition: multiform views. Coordinate: linked highlighting. [p.294]

<a id="filmfinder"></a>

## FilmFinder

- **What: Data.** Table: nine value attributes. [p.326]
- **How: Encode.** Scatterplot; detail view with text/images. [p.326]
- **How: Facet.** Multiform, overview–detail. [p.326]
- **How: Reduce.** Item filtering. [p.326]

<a id="fisheye-lens"></a>

## Fisheye Lens

- **What: Data.** Any data. [p.354]
- **How: Encode.** Any layout. [p.354]
- **How: Reduce.** Embed: distort with fisheye; single focus, local radial region, moveable lens interaction metaphor. [p.354]

<a id="flexible-isosurfaces"></a>

## Flexible Isosurfaces

- **What: Data.** Spatial field. [p.211]
- **What: Derived.** Geometry: surfaces. Tree: simplified contour tree. [p.211]
- **How: Encode.** Surfaces: use given. Tree: line marks, vertical spatial position encodes isovalue. [p.211]
- **Why: Tasks.** Query shape. [p.211]
- **Scale.** One dozen contour levels. [p.211]
- "The flexible isosurfaces idiom uses one more level of derived data, the simplified contour tree, to help users find structure that would be hidden with the standard single-level approach." [p.210]

<a id="force-directed-placement"></a>

## Force-Directed Placement

- **What: Data.** Network. [p.231]
- **How: Encode.** Point marks for nodes, connection marks for links. [p.231]
- **Why: Tasks.** Explore topology, locate paths. [p.231]
- **Scale.** Nodes: dozens/hundreds. Links: hundreds. Node/link density: L < 4N [p.231]

<a id="geographically-weighted-boxplots"></a>

## Geographically Weighted Boxplots

- **What: Data.** Geographic geometry with area boundaries. Table: Key attribute (area), several quantitative value attributes. Table: Five-number statistical summary distributions for each original attribute. [p.340]
- **What: Derived.** Multidimensional table: key attribute (area), key attribute (scale), quantitative value attributes (geographically weighted statistical summaries for each area at multiple scales). [p.340]
- **How: Encode.** Boxplot. [p.340]
- **How: Facet.** Superimposed layers: global boxplot as gray background, current-scale boxplot as green foreground. [p.340]
- **How: Reduce.** Spatial aggregation. [p.340]

<a id="geometric-zooming"></a>

## Geometric Zooming

- "With geometric zooming, the fundamental appearance of objects is fixed, and moving the viewpoint simply changes the size at which they are drawn in image space." [p.280]

<a id="grouseflocks"></a>

## GrouseFlocks

- **What: Data.** Network. [p.241]
- **What: Derived.** Cluster hierarchy atop original network. [p.241]
- **What: Encode.** Connection marks for original network, containment marks for cluster hierarchy. [p.241]

<a id="heatmaps"></a>

## Heatmaps

- **What: Data.** Table: two categorical key attributes (genes, conditions), one quantitative value attribute (activity level for gene in condition). [p.185]
- **How: Encode.** 2D matrix alignment of area marks, diverging colormap. [p.185]
- **Why: Task.** Find clusters, outliers; summarize. [p.185]
- **Scale.** Items: one million. Categorical attribute levels: hundreds. Quantitative attribute levels: 3–11. [p.185]

<a id="hierarchical-edge-bundles"></a>

## Hierarchical Edge Bundles

- **What: Data.** Compound graph: network, hierarchy whose leaves are nodes in network. [p.319]
- **How: Encode.** Back layer shows hierarchy with containment marks colored gray, middle layer shows network links colored red–green, front layer shows nodes colored gray. [p.319]
- **How: Facet.** Superimpose static layers, distinguished with color. [p.319]

<a id="hierarchical-parallel-coordinates"></a>

## Hierarchical Parallel Coordinates

- **What: Data.** Table. [p.337]
- **What: Derived.** Cluster hierarchy atop original table of items. Five per-cluster attributes: count, mean, min, max, depth. [p.337]
- **How: Encode.** Parallel coordinates. Color clusters by proximity in hierarchy. [p.337]
- **How: Reduce.** Interactive item aggregation to change level of detail. [p.337]
- **Scale.** Items: 10,000–100,000. Clusters: one dozen. [p.337]
- Note: The box and the text disagree on scale and the book does not reconcile them: the text says hundreds of thousands of items, and Figure 13.9(c) shows dozens of clusters for 230,000 items [pp.336-337].

<a id="highlighting"></a>

## Highlighting

- "The action of selection is very closely tied to highlighting, where the elements that were chosen are indicated by changing their visual appearance in some way." [p.276]

<a id="histograms"></a>

## Histograms

- **What: Data.** Table: one quantitative value attribute. [p.331]
- **What: Derived.** Derived table: one derived ordered key attribute (bin), one derived quantitative value attribute (item count per bin). [p.331]
- **How: Encode.** Rectilinear layout. Line mark with aligned position to express derived value attribute. Position: key attribute. [p.331]

<a id="hyperbolic-geometry"></a>

## Hyperbolic Geometry

- **What: Data.** Tree or network. [p.356]
- **How: Encode.** Hyperbolic layout. [p.356]
- **How: Reduce.** Embed: distort by projecting from hyperbolic to Euclidean space; single global radial focus; hyperbolic translation interaction metaphor. [p.356]

<a id="improvise"></a>

## Improvise

- **What: Data.** Geographic and multidimensional table (census data): one key attribute (county), many quantitative attributes (demographic information). [p.303]
- **How: Encode.** Scatterplot matrix, parallel coordinates, choropleth map with size-coded city points, bird’s-eye map overview, scatterplot, reorderable text lists, text matrix. Bivariate sequential–sequential colormap. [p.303]
- **How: Facet.** Partition: small-multiple, multiform, overview–detail views; linked highlighting. [p.303]

<a id="layer-oriented-time-series-vis"></a>

## Layer-Oriented Time-Series Vis

- "Figure 6.8 shows an example that is similar on the surface to the previous one, but in this case 3D is used with care and the design is well justified [Lopez-Hernandez et al. 10]." [p.153]
- "This drawer interface does use 3D, but with many constraints." [p.153]

<a id="line-charts"></a>

## Line Charts

- **What: Data.** Table: one quantitative value attribute, one ordered key attribute. [p.181]
- **How: Encode.** Dot chart with connection marks between dots. [p.181]
- **Why.** Show trend. [p.181]
- **Scale.** Key attribute: hundreds of levels. [p.181]

<a id="lineup"></a>

## LineUp

- **What: Data.** Table. [p.273]
- **What: Derived.** Ordered attribute: weighted combination of selected attributes. [p.273]
- **How: Encode.** Stacked bar charts, slope graphs. [p.273]
- **How: Manipulate.** Reorder, realign, animated transitions. [p.273]
- **Why: Task.** Compare rankings, distributions. [p.273]

<a id="multidimensional-transfer-functions"></a>

## Multidimensional Transfer Functions

- **What: Data.** 3D spatial field. [p.212]
- **What: Derived.** 3D spatial field: gradient of original field. [p.212]
- **What: Derived.** Table: two key attributes, values binned from min to max for both data and derived data. One derived quantitative value attribute (item count per bin). [p.212]
- **How: Encode.** 3D view: use given spatial field data, color and opacity from multidimensional transfer function. Joint histogram view: area marks in 2D matrix alignment, grayscale sequential colormap. [p.212]

<a id="multiform-overview-detail-microarrays"></a>

## Multiform Overview–Detail Microarrays

- **What: Data.** Multidimensional table: one categorical key attribute (gene), one ordered key attribute (time), one quantitative value attribute (microarray measurement of gene activity at time). [p.298]
- **What: Derived.** Three quantitative value attributes: (value change, percentage of max value, fold change). [p.298]
- **Why: Tasks.** Locate, identify, and compare; distribution, trend, and similarity. Produce. [p.298]
- **How: Encode.** Line charts, scatterplots, lists. [p.298]
- **How: Facet.** Partition into multiform views. Coordinate with linked highlighting. Overview+detail filtering of time range. Superimpose line charts. [p.298]

<a id="multilevel-force-directed-placement-sfdp"></a>

## Multilevel Force-Directed Placement (sfdp)

- **What: Data.** Network. [p.233]
- **What: Derived.** Cluster hierarchy atop original network. [p.233]
- **What: Encode.** Point marks for nodes, connection marks for links. [p.233]
- **Why: Tasks.** Explore topology, locate paths and clusters. [p.233]
- **Scale.** Nodes: 1000–10,000. Links: 1000–10,000. Node/link density: L < 4N. [p.233]

<a id="nonlinear-magnification-fields"></a>

## Nonlinear Magnification Fields

- **What: Data.** Any data. [p.359]
- **How: Encode.** Any layout. [p.359]
- **How: Reduce.** Embed: distort with magnification fields; multiple foci, local arbitrary regions, lens or stretch or data-driven interaction metaphors. [p.359]

<a id="normalized-stacked-bar-charts"></a>

## Normalized Stacked Bar Charts

- **What: Data.** Multidimensional table: one quantitative value attribute, two categorical key attributes. [p.195]
- **What: Derived.** One quantitative value attribute (normalized version of original attribute). [p.195]
- **Why: Task.** Part–whole relationship. [p.195]
- **How: Encode.** Line marks with length channel; rectilinear layout. [p.195]
- **Scale.** One dozen categories for stacked attribute. Several dozen categories for axis attribute. [p.195]

<a id="parallel-coordinates"></a>

## Parallel Coordinates

- **What: Data.** Table: many value attributes. [p.191]
- **How: Encode.** Parallel layout: horizontal spatial position used to separate axes, vertical spatial position used to express value along each aligned axis with connection line marks as segments between them. [p.191]
- **Why: Tasks.** Find trends, outliers, extremes, correlation. [p.191]
- **Scale.** Attributes: dozens along secondary axis. Items: hundreds. [p.191]

<a id="pie-charts"></a>

## Pie Charts

- **What: Data.** Table: one quantitative attribute, one categorical attribute. [p.195]
- **Why: Task.** Part–whole relationship. [p.195]
- **How: Encode.** Area marks (wedges) with angle channel; radial layout. [p.195]
- **Scale.** One dozen categories. [p.195]
- "Despite their popularity, pie charts are clearly problematic when considered according to the visual channel properties discussed in Section 5.5." [p.193]

<a id="pivotgraph"></a>

## PivotGraph

- **What: Data.** Network. [p.383]
- **What: Derived.** Derived network of aggregate nodes and links by roll-up into two chosen attributes. [p.383]
- **Why: Tasks.** Cross-attribute comparison of node groups. [p.383]
- **How: Encode.** Nodes linked with connection marks, size. [p.383]
- **How: Manipulate.** Change: animated transitions. [p.383]
- **How: Reduce.** Aggregation, filtering. [p.383]
- **Scale.** Nodes/links in original network: unlimited. Roll-up attributes: 2. Levels per roll-up attribute: several, up to one dozen. [p.383]

<a id="polar-area-charts"></a>

## Polar Area Charts

- **What: Data.** Table: one quantitative attribute, one categorical attribute. [p.195]
- **Why: Task.** Part–whole relationship. [p.195]
- **How: Encode.** Area marks (wedges) with length channel; radial layout. [p.195]
- **Scale.** One dozen categories. [p.195]

<a id="radial-bar-charts"></a>

## Radial Bar Charts

- **What: Data.** Table: one quantitative attribute, one categorical attribute. [p.193]
- **How: Encode.** Length coding of line marks; radial layout. [p.193]

<a id="scatterplot-matrix-splom"></a>

## Scatterplot Matrix (SPLOM)

- **What: Data.** Table. [p.186]
- **What: Derived.** Ordered key attribute: list of original attributes. [p.186]
- **How: Encode.** Scatterplots in 2D matrix alignment. [p.186]
- **Why: Task.** Find correlation, trends, outliers. [p.186]
- **Scale.** Attributes: one dozen. Items: dozens to hundreds. [p.186]

<a id="scatterplots"></a>

## Scatterplots

- **What: Data.** Table: two quantitative value attributes. [p.173]
- **How: Encode.** Express values with horizontal and vertical spatial position and point marks. [p.173]
- **Why: Task.** Find trends, outliers, distribution, correlation; locate clusters. [p.173]
- **Scale.** Items: hundreds. [p.173]

<a id="shape-channel"></a>

## Shape Channel

- "The shape channel cannot be applied to area marks because their shape is constrained by definition." [p.263]

<a id="similarity-clustered-streamlines"></a>

## Similarity-Clustered Streamlines

- **What: Data.** Spatial field: 3D vector field. [p.218]
- **What: Derived.** Geometry: streamlines or pathlines. [p.218]
- **What: Derived.** One attribute per streamline/pathline (signature). [p.218]
- **What: Derived.** Cluster hierarchy of streamlines/pathlines. [p.218]
- **How: Encode.** Use derived geometry of lines, color, and opacity according to cluster. [p.218]
- **Why: Tasks.** Find features, query shape. [p.218]
- **Scale.** Field: millions of samples. Geometry: hundreds of streamlines. [p.218]

<a id="size-channels"></a>

## Size Channels

- "Size is a magnitude channel suitable for ordered data. It interacts with most other channels: when marks are too small, encodings in another channel such as shape or orientation simply cannot be seen." [p.261]

<a id="solarplot"></a>

## SolarPlot

- **What: Data.** Table: one quantitative attribute. [p.335]
- **What: Derived.** Derived table: one derived ordered key attribute (bin), one derived quantitative value attribute (item count per bin). Number of bins interactively controlled. [pp.335-336]
- **How: Encode.** Radial layout, line marks. Line length: express derived value attribute; angle: key attribute. [p.336]
- **How: Reduce.** Item aggregation. [p.336]
- **Scale.** Original items: unlimited. Derived bins: proportional to screen space allocated. [p.336]

<a id="stacked-bar-charts"></a>

## Stacked Bar Charts

- **What: Data.** Multidimensional table: one quantitative value attribute, two categorical key attributes. [p.178]
- **How: Encode.** Bar glyph with length-coded subcomponents of value attribute for each category of secondary key attribute. Separate bars by category of primary key attribute. [p.178]
- **Why: Task.** Part-to-whole relationship, lookup values, find trends. [p.178]
- **Scale.** Key attribute (main axis): dozens to hundreds of levels. Key attribute (stacked glyph axis): several to one dozen [p.178]

<a id="streamgraphs"></a>

## Streamgraphs

- **What: Data.** Multidimensional table: one quantitative value attribute (counts), one ordered key attribute (time), one categorical key attribute (artist). [p.179]
- **What: Derived.** One quantitative attribute (for layer ordering). [p.179]
- **How: Encode.** Use derived geometry showing artist layers across time, layer height encodes counts. [p.179]
- **Scale.** Key attributes (time, main axis): hundreds of time points. Key attributes (artists, short axis): dozens to hundreds [p.179]

<a id="stretch-and-squish-navigation"></a>

## Stretch and Squish Navigation

- **What: Data.** Any data. [p.358]
- **How: Encode.** Any layout. [p.358]
- **How: Reduce.** Embed: distort with stretch and squish; multiple foci, global rectangular regions, stretch and squish navigation interaction metaphor. [p.358]

<a id="superimposed-line-charts"></a>

## Superimposed Line Charts

- **What: Data.** Multidimensional table: one ordered key attribute (time), one categorical key attribute (machine), one quantitative value attribute (CPU utilization). [p.316]
- **How: Encode.** Line charts, colored by machine attribute. [p.316]
- **How: Facet.** Superimpose: static layers, distinguished with color. [p.316]
- **Scale.** Ordered key attribute: hundreds. Categorical key attribute: one dozen. [p.316]

<a id="texture-and-stippling"></a>

## Texture and Stippling

- "The term stippling means to fill in regions of drawing with short strokes. It is a special case of texture." [p.265]

<a id="toolglass-and-magic-lenses"></a>

## Toolglass and Magic Lenses

- **What: Data.** Spatial, quantitative curvature attribute across surface. [p.351]
- **How: Encode.** Use given, color by curvature. [p.351]
- **How: Reduce.** Embed: superimpose. [p.351]

<a id="topographic-terrain-map"></a>

## Topographic Terrain Map

- **What: Data.** 2D spatial field; geographic data. [p.208]
- **What: Derived.** Geometry: set of isolines computed from field. [p.208]
- **How: Encode.** Use given geographic data geometry of points, lines, and region marks. Use derived geometry as line marks (blue). [p.208]
- **Why: Tasks.** Query shape. [p.208]
- **Scale.** Dozens of contour levels. [p.208]

<a id="treemaps"></a>

## Treemaps

- **What: Data.** Tree. [p.239]
- **How: Encode.** Area marks and containment, with rectilinear layout. [p.239]
- **Why: Tasks.** Query attributes at leaf nodes. [p.239]
- **Scale.** Leaf nodes: one million. Links: one million. [p.239]

<a id="trellis"></a>

## Trellis

- **What: Data.** Multidimensional table: three categorical key attributes, one quantitative value attribute. [p.309]
- **What: Derived.** Medians for each partition. [p.309]
- **How: Encode.** Dot charts aligned in 2D matrix. [p.309]
- **How: Facet.** Partitioned by any combination of keys into regions. [p.309]

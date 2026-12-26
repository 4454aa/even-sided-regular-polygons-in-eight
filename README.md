<div align="center">

# Congruent dissections of regular polygons

[中文](README-zh.md) · [Proof (Chinese)](proof/proof.pdf) · [SVG](decagon/decagon8.svg) · [WebM](decagon/decagon.webm) · [Offline demo](decagon/demo.html) · [Certificate](decagon/decagon8.json)

<p><a href="decagon/decagon8.svg"><img src="decagon/decagon8.svg" width="640" alt="A regular decagon in eight congruent parts"></a></p>

A regular decagon in eight congruent parts

</div>

## Regular decagon

The eight congruent parts are finite unions of closed polygons with pairwise disjoint interiors. Each part consists of 34 convex cells, grouped into 21 edge-connected components; contact at a single point does not merge components.

Let ζ = exp(2πi/5), A = ζ²/2, and G(z) = A + ζ(z − A). With H = {id, conjugation, −id, −conjugation}, the eight parts are h(P) and h(G(P)), for h in H.

The [coordinate certificate](decagon/decagon8.json) is checked using exact integer arithmetic. The checker verifies containment, disjoint interiors of all 272 convex cells (36,856 pairs), and equality of the total area.

Run from the repository root (Python 3, standard library only):

    python -B decagon/verify.py

## General construction

The [Chinese proof manuscript](proof/proof.pdf) investigates a construction of 4a congruent parts of a regular n-gon for each positive divisor a of n, using dihedral subgroups and orbit matching. Its appendix describes finite rules for the eight-part case. The [auxiliary checker](proof/check8.py) verifies the local flows and integer bounds in that appendix:

    python -B proof/check8.py

The general argument is an AI-assisted proof manuscript for independent mathematical review, not a formally verified theorem. The explicit decagon certificate is independently checkable.

## Regular octagon in twelve congruent parts

<p align="center"><a href="octagon/octagon12.svg"><img src="octagon/octagon12.svg" width="640" alt="A regular octagon in twelve congruent parts"></a></p>

The [exact coordinate certificate](octagon/octagon12.json) specifies twelve rigid placements of a single prototype. Each part uses 108 elementary triangles, grouped into 38 edge-connected components. All 1296 elementary triangles cover the octagon exactly once. The [SVG](octagon/octagon12.svg) compares all twelve placements and corresponding fragments. [Offline demo](octagon/demo.html) · [WebM](octagon/octagon.webm). Run `python -B octagon/verify.py` to check the certificate.

## Two further infinite families

Every regular $2n$-gon ($n\ge 2$) admits a $6n$-part dissection, and every regular $4n$-gon ($n\ge 1$) admits a $6n$-part dissection. The [constructive proof (Chinese)](proof/sector3.pdf) uses two finite triangular boards tiled by three-cell units, and rotations, a reflection and a translation. The two prototypes have 54 and 108 elementary triangles, respectively. The [integer checker](proof/sector3.py) verifies the board tilings and the exact cell multiplicities. Run `python -B proof/sector3.py 8 2`, or omit the arguments to check representative members of both families.

The [Chaoli table](https://chaoli.club/index.php/12478) lists $(8,12)$ as open (checked 2026-12-26). This comparison refers to that table.

## Reference

Qian Tang, [Regular polygons in four](https://github.com/dtq1997/regular-polygons-in-four).

Regenerate the diagram and offline demo with python -B tools/planar_boundary.py 10 --write.

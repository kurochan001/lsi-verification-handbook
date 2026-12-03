# SVG figures and editing guidelines

[日本語](README.ja.md)

A diagram for reading signal edges, pixel coordinates, ID-based ordering, and circuit connections in terms of positional relationships. Alongside Mermaid diagrams of procedures and configurations and comparison tables, use figures where a fixed layout helps explain the material.

| SVG | What to show | Main text and execution examples |
| --- | --- | --- |
| [Waveform holding ready/valid](ready-valid-hold.svg) | Holding valid and data while waiting, and the edge at which acceptance occurs | [ready/valid buffer](../../examples/local-stream/README.md) |
| [3x3 window and image edges](image-window-padding.svg) | Pixel coordinates, the position where the window aligns from the input, and 0 outside the image | [Window generation](../../examples/local-conv-window/README.md) / [Sobel IP](../../examples/local-image-sobel/README.md) / [Verification procedure](../method/image-processing-verification.md) |
| [Observation time and notification order](observation-order.svg) | Restore notification arrival order to observation time order, and handle completion and reset | [Multiclock UVM](../../examples/local-uvm-multiclock/README.md) / [UVM practical design](../method/uvm-practical-design.md) |
| [Observation of the Gray pointer](gray-pointer-sampling.svg) | When the source changes by 1 bit and the receiver skips the update | [Asynchronous FIFO](../../examples/local-async-fifo/README.md) |
| [AXI ID-based ordering](axi-id-order.svg) | Preserve order within each ID and reorder responses across different IDs | [AXI response ordering](../../examples/local-axi-reorder/README.md) |
| [RC circuit and control feedback path](spice-rc-loop.svg) | Connections of Vdrive, Rplant, and Cplant, and the relationship among ADC, RTL, and DAC | [SPICE co-simulation example](../../examples/local-spice-cosim/README.md) / [Verification procedure](../method/spice-cosimulation.md) |

Waveforms, timestamps, coordinates, and return order are examples used to explain the contract. This does not represent saved measured waveforms, verification results for all configurations, or guarantees of physical CDC and analog characteristics. Refer to the main text and evidence of each example for the applicable conditions and scope of execution verification.

The SVG itself is an editable vector original. Retain `viewBox`, `title`, `desc`, and the alternative text in the document. Convey meaning through cues other than color alone. Do not depend on external fonts, images, or scripts; when modifying numerical values or relationships in the figure, cross-check the main text, specification, and corresponding source. After editing, verify both the SVG syntax and the embedded display in the main text.

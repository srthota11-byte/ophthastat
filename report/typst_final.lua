-- Typst may only read files below the report folder, so _shared_final.R copies the figures there.
function Image(img)
  if quarto.doc.is_format("typst") then
    img.src = img.src:gsub("^%.%./results/final/figures", "_figures_final")
    return img
  end
end

-- Typst may only read files below the report folder, so _shared.R copies the figures there.
function Image(img)
  if quarto.doc.is_format("typst") then
    img.src = img.src:gsub("^%.%./results/report/figures", "_figures")
    return img
  end
end

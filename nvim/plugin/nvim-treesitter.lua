vim.pack.add({
	{ src = "https://github.com/nvim-treesitter/nvim-treesitter" },
})
require("nvim-treesitter").setup({})

-- Hints:
--   A uppercase letter followed `z` means recursive
--   zo: open one fold under the cursor
--   zc: close one fold under the cursor
--   za: toggle the folding
--   zv: open just enough folds to make the line in which the cursor is located not folded
--   zM: close all foldings
--   zR: open all foldings
local ts_disabled = {
	c = true,
	rust = true,
}

vim.api.nvim_create_autocmd("FileType", {
	group = vim.api.nvim_create_augroup("TS_SETUP", { clear = true }),
	callback = function(args)
		local ft = vim.bo[args.buf].filetype
		if ft == "" then
			return
		end
		local lang = vim.treesitter.language.get_lang(ft) or ft
		if ts_disabled[lang] then
			return
		end
		if pcall(vim.treesitter.start, args.buf, lang) then
			vim.bo[args.buf].indentexpr = "v:lua.require'nvim-treesitter'.indentexpr()"
			for _, win in ipairs(vim.fn.win_findbuf(args.buf)) do
				vim.wo[win][0].foldmethod = "expr"
				vim.wo[win][0].foldexpr = "v:lua.vim.treesitter.foldexpr()"
				vim.wo[win][0].foldenable = false
			end
		end
	end,
})

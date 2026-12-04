--- src: https://github.com/neovim/nvim-lspconfig/blob/master/lsp/idris2_lsp.lua
---@brief
---
--- https://github.com/idris-community/idris2-lsp
---
--- A fork of the Idris 2 compiler with an LSP frontend. It links against a
--- specific compiler commit, so it has to be built with the very same Idris 2
--- version that is on $PATH; pack install-app idris2-lsp takes care of that.
---

---@type vim.lsp.Config
return {
	cmd = { "idris2-lsp" },
	filetypes = { "idris2" },
	root_dir = function(bufnr, on_dir)
		-- *.ipkg as a string does not work (vim.fs.find compares names
		-- literally), hence the predicate. The .ipkg also outranks .git.
		on_dir(vim.fs.root(bufnr, {
			function(name)
				return name:match("%.ipkg$") ~= nil
			end,
			".git",
		}))
	end,
}

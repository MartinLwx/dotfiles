vim.api.nvim_create_autocmd("VimEnter", {
	callback = function()
		if vim.fn.argc() == 0 and vim.fs.root(vim.uv.cwd(), ".git") then
			vim.schedule(function()
				vim.cmd("CodeDiff")
			end)
		end
	end,
})

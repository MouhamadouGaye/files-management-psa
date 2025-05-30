from weasyprint import HTML

HTML(string="<h1>Hello, PDF World!</h1>").write_pdf("hello.pdf")

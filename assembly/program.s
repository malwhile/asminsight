	.file	"program.c"
	.text
	.p2align 4
	.globl	sub_3000
	.type	sub_3000, @function
sub_3000:
	endbr64
	pushq	%rbx
	movq	%rdi, %rbx
	call	rand@PLT
	movslq	%eax, %rdx
	movq	%rdx, %rcx
	imulq	$1374389535, %rdx, %rdx
	movl	%ecx, %eax
	sarl	$31, %eax
	sarq	$35, %rdx
	subl	%eax, %edx
	leal	(%rdx,%rdx,4), %eax
	leal	(%rax,%rax,4), %eax
	subl	%eax, %ecx
	movsbl	(%rbx), %eax
	incl	%ecx
	testb	%al, %al
	jne	.L5
	jmp	.L1
	.p2align 4
	.p2align 3
.L12:
	leal	-65(%rcx,%rax), %edx
	movslq	%edx, %rax
	movl	%edx, %esi
	imulq	$1321528399, %rax, %rax
	sarl	$31, %esi
	sarq	$35, %rax
	subl	%esi, %eax
	imull	$26, %eax, %eax
	subl	%eax, %edx
	addl	$65, %edx
	movb	%dl, (%rbx)
.L4:
	movsbl	1(%rbx), %eax
	incq	%rbx
	testb	%al, %al
	je	.L1
.L5:
	leal	-65(%rax), %edx
	cmpb	$25, %dl
	jbe	.L12
	leal	-97(%rax), %edx
	cmpb	$25, %dl
	ja	.L4
	leal	-97(%rcx,%rax), %edx
	incq	%rbx
	movslq	%edx, %rax
	movl	%edx, %esi
	imulq	$1321528399, %rax, %rax
	sarl	$31, %esi
	sarq	$35, %rax
	subl	%esi, %eax
	imull	$26, %eax, %eax
	subl	%eax, %edx
	addl	$97, %edx
	movb	%dl, -1(%rbx)
	movsbl	(%rbx), %eax
	testb	%al, %al
	jne	.L5
.L1:
	movl	%ecx, %eax
	popq	%rbx
	ret
	.size	sub_3000, .-sub_3000
	.section	.rodata.str1.1,"aMS",@progbits,1
.LC0:
	.string	"%s\n"
	.text
	.p2align 4
	.globl	sub_2000
	.type	sub_2000, @function
sub_2000:
	endbr64
	pushq	%rbx
	movq	%rdi, %rdx
	movq	%rdi, %rbx
	xorl	%eax, %eax
	leaq	.LC0(%rip), %rsi
	movl	$2, %edi
	call	__printf_chk@PLT
	cmpb	$0, (%rbx)
	je	.L14
	.p2align 4
	.p2align 3
.L15:
	movb	$0, (%rbx)
	incq	%rbx
	cmpb	$0, (%rbx)
	jne	.L15
.L14:
	movl	$1, %eax
	popq	%rbx
	ret
	.size	sub_2000, .-sub_2000
	.section	.rodata.str1.1
.LC1:
	.string	"input: "
.LC2:
	.string	"Error reading input\n"
.LC3:
	.string	"\n"
	.section	.text.startup,"ax",@progbits
	.p2align 4
	.globl	sub_1000
	.type	sub_1000, @function
sub_1000:
	endbr64
	pushq	%rbx
	leaq	.LC1(%rip), %rsi
	movl	$2, %edi
	xorl	%eax, %eax
	subq	$256, %rsp
	call	__printf_chk@PLT
	movq	stdin(%rip), %rdx
	movq	%rsp, %rbx
	movl	$256, %esi
	movq	%rbx, %rdi
	call	fgets@PLT
	testq	%rax, %rax
	je	.L22
	leaq	.LC3(%rip), %rsi
	movq	%rbx, %rdi
	call	strcspn@PLT
	xorl	%edi, %edi
	movb	$0, (%rsp,%rax)
	call	time@PLT
	movl	%eax, %edi
	call	srand@PLT
	movq	%rbx, %rdi
	call	sub_3000
	movq	%rbx, %rdi
	call	sub_2000
	xorl	%eax, %eax
.L18:
	addq	$256, %rsp
	popq	%rbx
	ret
.L22:
	movq	stderr(%rip), %rdi
	leaq	.LC2(%rip), %rdx
	movl	$2, %esi
	call	__fprintf_chk@PLT
	movl	$1, %eax
	jmp	.L18
	.size	sub_1000, .-sub_1000
	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
	.section	.note.gnu.property,"a"
	.align 8
	.long	1f - 0f
	.long	4f - 1f
	.long	5
0:
	.string	"GNU"
1:
	.align 8
	.long	0xc0000002
	.long	3f - 2f
2:
	.long	0x3
3:
	.align 8
4:

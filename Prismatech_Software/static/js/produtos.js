// Lista para armazenar os produtos selecionados
let produtosSelecionados = [];

// Autocomplete: busca produtos enquanto digita
const searchInput = document.getElementById('searchNome');
const sugestoesDiv = document.getElementById('sugestoes');

searchInput.addEventListener('input', async () => {
    const nome = searchInput.value.trim();
    sugestoesDiv.innerHTML = '';

    if (nome.length < 1) return;

    try {
        const response = await fetch(`/pedidos/buscar?nome=${encodeURIComponent(nome)}&codigo=`);
        if (!response.ok) throw new Error("Erro na busca");

        const produtos = await response.json();

        produtos.forEach(prod => {
            const div = document.createElement('div');
            div.classList.add('p-2', 'bg-light', 'mb-1', 'opcao', 'd-flex', 'align-items-center');
            div.style.cursor = 'pointer';

            // Imagem do produto
            const img = document.createElement('img');
            img.src = `/static/uploads/${prod.imagem}`;
            img.alt = prod.nome;
            img.width = 40;
            img.classList.add('me-2', 'border', 'rounded');

            // Texto (nome + preço)
            const span = document.createElement('span');
            span.textContent = `${prod.nome} - R$ ${prod.preco.toFixed(2)}`;

            div.appendChild(img);
            div.appendChild(span);

            div.addEventListener('click', () => {
                adicionarProduto(prod);
                searchInput.value = '';
                sugestoesDiv.innerHTML = '';
            });

            sugestoesDiv.appendChild(div);
        });
    } catch (error) {
        console.error("Erro ao buscar produtos:", error);
    }
});

// Fecha as sugestões se clicar fora
document.addEventListener('click', function (e) {
    if (!sugestoesDiv.contains(e.target) && e.target !== searchInput) {
        sugestoesDiv.innerHTML = '';
    }
});

// Adiciona produto à lista e atualiza a tabela
function adicionarProduto(produto) {
    const index = produtosSelecionados.findIndex(p => p.id === produto.id);

    if (index > -1) {
        produtosSelecionados[index].quantidade++;
    } else {
        produto.quantidade = 1;
        produtosSelecionados.push(produto);
    }

    renderTabela();
}

// Atualiza a tabela com os produtos selecionados
function renderTabela() {
    const tbody = document.getElementById("produtos-body");
    tbody.innerHTML = '';

    produtosSelecionados.forEach((prod, index) => {
        const subtotal = prod.preco * prod.quantidade;

        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td>
                <img src="/static/uploads/${prod.imagem}" alt="${prod.nome}" width="50" class="border rounded">
            </td>
            <td>
                <input type="hidden" name="produto_id[]" value="${prod.id}">
                ${prod.nome}
            </td>
            <td>
                <input type="number" name="quantidade[]" value="${prod.quantidade}" min="1"
                    class="form-control quantidade-input"
                    onchange="atualizarQuantidade(${index}, this.value)">
            </td>
            <td>R$ <span class="preco">${prod.preco.toFixed(2)}</span></td>
            <td>R$ <span class="subtotal">${subtotal.toFixed(2)}</span></td>
            <td>
                <button type="button" class="btn btn-danger btn-sm" onclick="removerProduto(${index})">
                    <i class="bi bi-trash"></i>
                </button>
            </td>
        `;

        tbody.appendChild(tr);
    });

    atualizaTotalGeral();
}

// Atualiza a quantidade de um produto
function atualizarQuantidade(index, novaQtd) {
    if (produtosSelecionados[index]) {
        produtosSelecionados[index].quantidade = parseInt(novaQtd) || 1;
        renderTabela();
    }
}

// Remove um produto da lista
function removerProduto(index) {
    produtosSelecionados.splice(index, 1);
    renderTabela();
}

// Calcula o total geral do pedido
function atualizaTotalGeral() {
    let total = 0;
    produtosSelecionados.forEach(prod => {
        total += prod.preco * prod.quantidade;
    });
    document.getElementById("total-geral").textContent = total.toFixed(2);
}

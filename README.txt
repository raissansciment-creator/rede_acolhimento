REDE ANÔNIMA DE ACOLHIMENTO — MVP

1. Instale:
   pip install flask

2. Execute dentro da pasta:
   python app.py

3. Abra no navegador:
   http://127.0.0.1:5000

COMO TESTAR O PAREAMENTO:
- Abra o site em uma janela anônima/normal e escolha "Quero desabafar".
- Abra o site em outro navegador ou janela privada e escolha "Quero oferecer apoio".
- As duas janelas entrarão na mesma conversa.

LIMITAÇÕES IMPORTANTES:
- Este é um protótipo didático. As conversas ficam em memória e são apagadas ao encerrar
  ou reiniciar o servidor. Não é adequado para uso real com estudantes.
- O identificador temporário não é uma garantia de anonimato absoluto: o servidor e a
  infraestrutura de hospedagem podem registrar dados técnicos, como IP.
- Os filtros por palavras são demonstrativos e não compreendem contexto, ironia ou variações
  de linguagem. Revisem e testem as listas antes da apresentação.
- O alerta automático não diagnostica nem confirma risco. Ele apenas exibe orientação.
- Para uso real, é necessário HTTPS, proteção contra abuso, revisão humana, política de
  privacidade, controle de acesso e um protocolo de segurança aprovado pela instituição.
- Troque app.secret_key por uma chave aleatória mantida em variável de ambiente.

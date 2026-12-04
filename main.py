'''Mini ComfyUI-style node workflow demo (stdlib only).'''
from dataclasses import dataclass, field
from typing import Callable, Any

@dataclass
class Node:
    name: str
    fn: Callable[..., Any]
    inputs: list[str] = field(default_factory=list)

class Workflow:
    def __init__(self):
        self.nodes: dict[str, Node] = {}
    def add(self, node: Node):
        self.nodes[node.name] = node
        return self
    def run(self) -> dict[str, Any]:
        done, visiting = {}, set()
        def resolve(name: str):
            if name in done:
                return done[name]
            if name in visiting:
                raise ValueError(f'cycle at {name}')
            visiting.add(name)
            node = self.nodes[name]
            args = [resolve(dep) for dep in node.inputs]
            done[name] = node.fn(*args)
            visiting.remove(name)
            return done[name]
        for name in self.nodes:
            resolve(name)
        return done

def prompt_node():
    return {'prompt': 'a red cube on a desk', 'steps': 4}

def encoder_node(prompt: dict):
    return {'embedding': [len(prompt['prompt']) % 7, prompt['steps']]}

def sampler_node(encoded: dict):
    e = encoded['embedding']
    return {'latent': [v * 2 + 1 for v in e]}

def decoder_node(latent: dict):
    pixels = latent['latent']
    colors = ' '.join(f'#{max(0, min(255, v * 40)):02x}' for v in pixels)
    return 'PPM-like image: ' + colors

if __name__ == '__main__':
    wf = Workflow()
    wf.add(Node('prompt', prompt_node))
    wf.add(Node('encode', encoder_node, ['prompt']))
    wf.add(Node('sample', sampler_node, ['encode']))
    wf.add(Node('decode', decoder_node, ['sample']))
    result = wf.run()
    print('Workflow nodes:', list(result))
    print('Prompt:', result['prompt']['prompt'])
    print('Output:', result['decode'])
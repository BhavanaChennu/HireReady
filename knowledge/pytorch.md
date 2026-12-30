A PyTorch training step: forward pass, compute the loss, optimizer.zero_grad(), loss.backward(), optimizer.step().

Autograd records operations on tensors with requires_grad=True and computes gradients by backpropagation.

Use model.eval() to switch dropout and batch norm to inference behaviour, and torch.no_grad() to stop gradient tracking.

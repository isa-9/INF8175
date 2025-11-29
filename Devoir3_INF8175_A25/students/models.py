import nn
from backend import PerceptronDataset, RegressionDataset, DigitClassificationDataset


class PerceptronModel(object):
    def __init__(self, dimensions: int) -> None:
        """
        Initialize a new Perceptron instance.

        A perceptron classifies data points as either belonging to a particular
        class (+1) or not (-1). `dimensions` is the dimensionality of the data.
        For example, dimensions=2 would mean that the perceptron must classify
        2D points.
        """
        self.w = nn.Parameter(1, dimensions)

    def get_weights(self) -> nn.Parameter:
        """
        Return a Parameter instance with the current weights of the perceptron.
        """
        return self.w

    def run(self, x: nn.Constant) -> nn.Node:
        """
        Calculates the score assigned by the perceptron to a data point x.

        Inputs:
            x: a node with shape (1 x dimensions)
        Returns: a node containing a single number (the score)
        """
        "*** TODO: COMPLETE HERE FOR QUESTION 1 ***"
        return nn.DotProduct(x, self.w)

    def get_prediction(self, x: nn.Constant) -> int:
        """
        Calculates the predicted class for a single data point `x`.

        Returns: 1 or -1
        """
        "*** TODO: COMPLETE HERE FOR QUESTION 1 ***"
        scalar = nn.as_scalar(self.run(x))
        return 1 if scalar >= 0 else -1

    def train(self, dataset: PerceptronDataset) -> None:
        """
        Train the perceptron until convergence.
        """
        "*** TODO: COMPLETE HERE FOR QUESTION 1 ***"

        modified = True
        while modified:
            modified = False
            for x,y in dataset.iterate_once(1):
                y_predict = self.get_prediction(x)
                if y_predict != nn.as_scalar(y):
                    self.w.update(x, nn.as_scalar(y))
                    modified = True


class RegressionModel(object):
    """
    A neural network model for approximating a function that maps from real
    numbers to real numbers. The network should be sufficiently large to be able
    to approximate sin(x) on the interval [-2pi, 2pi] to reasonable precision.
    """

    def __init__(self) -> None:
        # Initialize your model parameters here
        "*** TODO: COMPLETE HERE FOR QUESTION 2 ***"
        self.dim_layers = 30
        self.n_layers = 3
        self.learning_rate = 0.1
        self.batch_size = 100

        self.w : list[nn.Parameter] = []
        self.b : list[nn.Parameter] = []
        for i in range(self.n_layers):
            old_dim = self.dim_layers if i > 0 else 1
            cur_dim = self.dim_layers

            self.w.append(nn.Parameter(old_dim, cur_dim))
            self.b.append(nn.Parameter(1, cur_dim))
        
        self.w.append(nn.Parameter(cur_dim, 1))
        self.b.append(nn.Parameter(1, 1))


    def run(self, x: nn.Constant) -> nn.Node:
        """
        Runs the model for a batch of examples.

        Inputs:
            x: a node with shape (batch_size x 1)
        Returns:
            A node with shape (batch_size x 1) containing predicted y-values
        """
        "*** TODO: COMPLETE HERE FOR QUESTION 2 ***"

        tmp = nn.Linear(x, self.w[0])
        z = nn.AddBias(tmp, self.b[0])

        for i in range(1, self.n_layers + 1):
            last_a = nn.ReLU(z) if i < self.n_layers else z # Fonction identité pour dernière couche
            tmp = nn.Linear(last_a, self.w[i])
            z = nn.AddBias(tmp, self.b[i])

        return z

    def get_loss(self, x: nn.Constant, y: nn.Constant) -> nn.Node:
        """
        Computes the loss for a batch of examples.

        Inputs:
            x: a node with shape (batch_size x 1)
            y: a node with shape (batch_size x 1), containing the true y-values
                to be used for training
        Returns: a loss node
        """
        "*** TODO: COMPLETE HERE FOR QUESTION 2 ***"
        y_predicted = self.run(x)
        
        return nn.SquareLoss(y_predicted, y)
        

    def train(self, dataset: RegressionDataset) -> None:
        """
        Trains the model.
        """
        "*** TODO: COMPLETE HERE FOR QUESTION 2 ***"
        for x,y in dataset.iterate_forever(self.batch_size):
            loss = self.get_loss(x,y)
            if nn.as_scalar(loss) < 0.015:
                break
            
            gradients = nn.gradients(loss, self.w + self.b)
            gradients_w = gradients[:len(self.w)]
            gradients_b = gradients[len(self.w):]

            for i in range(len(self.w)):
                self.w[i].update(gradients_w[i], -self.learning_rate)

            for i in range(len(self.b)):
                self.b[i].update(gradients_b[i], -self.learning_rate)



class DigitClassificationModel(object):
    """
    A model for handwritten digit classification using the MNIST dataset.

    Each handwritten digit is a 28x28 pixel grayscale image, which is flattened
    into a 784-dimensional vector for the purposes of this model. Each entry in
    the vector is a floating point number between 0 and 1.

    The goal is to sort each digit into one of 10 classes (number 0 through 9).

    (See RegressionModel for more information about the APIs of different
    methods here. We recommend that you implement the RegressionModel before
    working on this part of the project.)
    """

    def __init__(self) -> None:
        # Initialize your model parameters here
        "*** TODO: COMPLETE HERE FOR QUESTION 3 ***"
        self.dim_layers = 200
        self.n_layers = 3
        self.learning_rate = 0.1
        self.batch_size = 150

        self.w : list[nn.Parameter] = []
        self.b : list[nn.Parameter] = []
        for i in range(self.n_layers):
            old_dim = self.dim_layers if i > 0 else 784
            cur_dim = self.dim_layers

            self.w.append(nn.Parameter(old_dim, cur_dim))
            self.b.append(nn.Parameter(1, cur_dim))
        
        self.w.append(nn.Parameter(cur_dim, 10))
        self.b.append(nn.Parameter(1, 10))

    def run(self, x: nn.Constant) -> nn.Node:
        """
        Runs the model for a batch of examples.

        Your model should predict a node with shape (batch_size x 10),
        containing scores. Higher scores correspond to greater probability of
        the image belonging to a particular class.

        Inputs:
            x: a node with shape (batch_size x 784)
        Output:
            A node with shape (batch_size x 10) containing predicted scores
                (also called logits)
        """
        "*** TODO: COMPLETE HERE FOR QUESTION 3 ***"
        tmp = nn.Linear(x, self.w[0])
        z = nn.AddBias(tmp, self.b[0])

        for i in range(1, self.n_layers + 1):
            last_a = nn.ReLU(z) if i < self.n_layers else z # Fonction identité pour dernière couche
            tmp = nn.Linear(last_a, self.w[i])
            z = nn.AddBias(tmp, self.b[i])

        return z

    def get_loss(self, x: nn.Constant, y: nn.Constant) -> nn.Node:
        """
        Computes the loss for a batch of examples.

        The correct labels `y` are represented as a node with shape
        (batch_size x 10). Each row is a one-hot vector encoding the correct
        digit class (0-9).

        Inputs:
            x: a node with shape (batch_size x 784)
            y: a node with shape (batch_size x 10)
        Returns: a loss node
        """
        "*** TODO: COMPLETE HERE FOR QUESTION 3 ***"
        y_predicted = self.run(x)
        
        return nn.SoftmaxLoss(y_predicted, y)

    def train(self, dataset: DigitClassificationDataset) -> None:
        """
        Trains the model.
        """
        "*** TODO: COMPLETE HERE FOR QUESTION 3 ***"
        for x,y in dataset.iterate_forever(self.batch_size):
            loss = self.get_loss(x,y)
            if dataset.get_validation_accuracy() >= 0.972:
                break
            
            gradients = nn.gradients(loss, self.w + self.b)
            gradients_w = gradients[:len(self.w)]
            gradients_b = gradients[len(self.w):]

            for i in range(len(self.w)):
                self.w[i].update(gradients_w[i], -self.learning_rate)

            for i in range(len(self.b)):
                self.b[i].update(gradients_b[i], -self.learning_rate)

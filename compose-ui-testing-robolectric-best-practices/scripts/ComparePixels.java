import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.file.Path;
import java.util.Arrays;
import javax.imageio.ImageIO;

class ComparePixels {
    public static void main(String[] args) {
        if (args.length != 2) {
            System.err.println("Usage: java ComparePixels.java reference.png actual.png");
            System.exit(2);
        }

        try {
            BufferedImage reference = readImage(args[0]);
            BufferedImage actual = readImage(args[1]);
            int width = reference.getWidth();
            int height = reference.getHeight();
            if (width != actual.getWidth() || height != actual.getHeight()) {
                System.out.printf("Dimensions differ: reference=%dx%d actual=%dx%d%n",
                        width, height, actual.getWidth(), actual.getHeight());
                System.exit(1);
            }

            long differences = 0;
            int[] referenceRow = new int[width];
            int[] actualRow = new int[width];
            for (int y = 0; y < height; y++) {
                reference.getRGB(0, y, width, 1, referenceRow, 0, width);
                actual.getRGB(0, y, width, 1, actualRow, 0, width);
                for (int x = 0; x < width; x++) {
                    if (referenceRow[x] != actualRow[x]) {
                        differences++;
                    }
                }
            }
            System.out.printf("Differing pixels: %d%n", differences);
            System.exit(differences == 0 ? 0 : 1);
        } catch (IOException | IllegalArgumentException error) {
            System.err.println("Comparison unavailable: " + error.getMessage());
            System.exit(2);
        }
    }

    private static BufferedImage readImage(String path) throws IOException {
        BufferedImage image = ImageIO.read(Path.of(path).toFile());
        if (image == null || image.isAlphaPremultiplied()
                || !image.getColorModel().getColorSpace().isCS_sRGB()
                || Arrays.stream(image.getColorModel().getComponentSize()).anyMatch(bits -> bits > 8)) {
            throw new IOException("expected an image with sRGB channels of at most 8 bits: " + path);
        }
        return image;
    }
}
